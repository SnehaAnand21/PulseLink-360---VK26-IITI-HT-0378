/**
 * PulseLink 360 Hybrid Client Engine
 * - Uses live Python/SQLite REST API (/api/v1/*) when served by backend/server.py.
 * - Falls back automatically to an in-browser state & 60s escalation engine
 *   when hosted statically (e.g., GitHub Pages) so the public prototype works
 *   end-to-end on mobile, tablet, and desktop with zero backend required.
 */
(function (global) {
  const STORAGE_KEY = 'pulselink360_static_state_v1';
  const CHANNEL_NAME = 'pulselink360_sync';
  const bc = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel(CHANNEL_NAME) : null;

  let backendMode = 'probing'; // 'backend' | 'static'

  function nowIso() {
    return new Date().toISOString().replace(/\.\d{3}Z$/, 'Z');
  }

  function defaultState() {
    return {
      team_id: 'VK26-IITI-HT-0378',
      ack_timeout_s: 60,
      patient_profile: {
        patient_id: 'PAT-VK26-0378',
        name: 'Bench Volunteer (PulseLink 360)',
        age: 66,
        conditions: 'Post-discharge cardiac monitoring, Hypertension',
        allergies: 'None reported',
        caregiver_name: 'Primary Caregiver',
        caregiver_phone: '+91-90000-00001',
        er_contact: 'Emergency Triage Desk (112 / Partner Clinic)',
      },
      telemetry_history: [],
      alerts: [],
      audit_log: [
        {
          id: 1,
          timestamp: nowIso(),
          event_type: 'SYSTEM_READY',
          detail: 'PulseLink 360 public responsive prototype initialized.',
        },
      ],
      next_alert_id: 1,
      next_audit_id: 2,
    };
  }

  function loadLocal() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw);
    } catch (_) {}
    const init = defaultState();
    saveLocal(init);
    return init;
  }

  function saveLocal(st) {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(st));
    } catch (_) {}
    if (bc) bc.postMessage({ type: 'state_updated' });
  }

  function sweepLocalEscalations(st) {
    const nowMs = Date.now();
    let changed = false;
    for (const a of st.alerts) {
      if (a.status === 'CAREGIVER_ALERTED') {
        const elapsed = (nowMs - Date.parse(a.created_at)) / 1000;
        if (elapsed >= st.ack_timeout_s) {
          a.status = 'ER_DISPATCHED';
          a.escalated_at = nowIso();
          st.audit_log.unshift({
            id: st.next_audit_id++,
            timestamp: a.escalated_at,
            event_type: 'ESCALATED_TO_ER',
            detail: `Alert #${a.id} unacknowledged for ${st.ack_timeout_s}s -> ER_DISPATCHED`,
          });
          changed = true;
        }
      }
    }
    if (changed) saveLocal(st);
  }

  function buildLocalStatus() {
    const st = loadLocal();
    sweepLocalEscalations(st);
    const nowMs = Date.now();
    const latest = st.telemetry_history.length ? st.telemetry_history[st.telemetry_history.length - 1] : null;
    const online = latest ? (nowMs - Date.parse(latest.received_at)) / 1000 <= 90 : false;

    const alerts = st.alerts.map((a) => {
      const elapsed = Math.floor((nowMs - Date.parse(a.created_at)) / 1000);
      return {
        ...a,
        seconds_until_escalation: a.status === 'CAREGIVER_ALERTED' ? Math.max(0, st.ack_timeout_s - elapsed) : 0,
      };
    });

    const active = alerts.find((a) => a.status === 'CAREGIVER_ALERTED' || a.status === 'ER_DISPATCHED' || a.status === 'ACKNOWLEDGED');
    const active_handoff = active
      ? {
          patient_id: st.patient_profile.patient_id,
          patient_name: st.patient_profile.name,
          age: st.patient_profile.age,
          conditions: st.patient_profile.conditions,
          caregiver: `${st.patient_profile.caregiver_name} (${st.patient_profile.caregiver_phone})`,
          er_contact: st.patient_profile.er_contact,
          trigger: active.trigger,
          status: active.status,
          location: {
            lat: active.lat,
            lon: active.lon,
            maps_url:
              active.lat != null && active.lon != null
                ? `https://maps.google.com/?q=${Number(active.lat).toFixed(6)},${Number(active.lon).toFixed(6)}`
                : null,
          },
        }
      : null;

    return {
      mode: 'static',
      team_id: st.team_id,
      server_time: nowIso(),
      ack_timeout_s: st.ack_timeout_s,
      device_online: online,
      patient_profile: st.patient_profile,
      latest_telemetry: latest,
      telemetry_history: st.telemetry_history.slice(-60),
      alerts: alerts.slice(0, 20),
      active_handoff,
      audit_log: st.audit_log.slice(0, 30),
    };
  }

  async function probeBackend() {
    try {
      const r = await fetch('/api/v1/status', { cache: 'no-store' });
      if (r.ok) {
        const ct = r.headers.get('content-type') || '';
        if (ct.includes('application/json')) {
          backendMode = 'backend';
          return await r.json();
        }
      }
    } catch (_) {}
    backendMode = 'static';
    return null;
  }

  async function getStatus() {
    if (backendMode === 'probing') {
      const data = await probeBackend();
      if (data) return { ...data, mode: 'backend' };
      return buildLocalStatus();
    }
    if (backendMode === 'backend') {
      try {
        const r = await fetch('/api/v1/status', { cache: 'no-store' });
        if (r.ok) return { ...(await r.json()), mode: 'backend' };
      } catch (_) {
        backendMode = 'static';
      }
    }
    return buildLocalStatus();
  }

  async function postTelemetry(pkt) {
    if (backendMode === 'probing') await getStatus();
    if (backendMode === 'backend') {
      try {
        const r = await fetch('/api/v1/telemetry', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(pkt),
        });
        if (r.ok) return await r.json();
      } catch (_) {}
    }

    const st = loadLocal();
    const row = {
      id: st.telemetry_history.length + 1,
      received_at: nowIso(),
      device_id: pkt.device_id || 'PL360-WEB-TWIN',
      hr_bpm: pkt.hr_bpm ?? null,
      spo2_pct: pkt.spo2_pct ?? null,
      temp_c: pkt.temp_c ?? null,
      accel_mag_g: pkt.accel_mag_g ?? null,
      sqi: pkt.sqi ?? null,
      battery_pct: pkt.battery_pct ?? 89,
      lat: pkt.lat ?? null,
      lon: pkt.lon ?? null,
      link_type: pkt.link_type || 'PUBLIC_WEB_TWIN',
    };
    st.telemetry_history.push(row);
    if (st.telemetry_history.length > 120) st.telemetry_history.shift();

    let createdAlert = null;
    if (pkt.is_alert) {
      createdAlert = {
        id: st.next_alert_id++,
        created_at: nowIso(),
        device_id: row.device_id,
        trigger: pkt.trigger || 'MANUAL_SOS',
        status: 'CAREGIVER_ALERTED',
        hr_bpm: row.hr_bpm,
        spo2_pct: row.spo2_pct,
        temp_c: row.temp_c,
        battery_pct: row.battery_pct,
        lat: row.lat,
        lon: row.lon,
        acknowledged_by: null,
      };
      st.alerts.unshift(createdAlert);
      st.audit_log.unshift({
        id: st.next_audit_id++,
        timestamp: createdAlert.created_at,
        event_type: 'ALERT_CREATED',
        detail: `Alert #${createdAlert.id} [${createdAlert.trigger}] -> CAREGIVER_ALERTED`,
      });
    }
    saveLocal(st);
    return { ok: true, alert: createdAlert };
  }

  async function createAlert(pkt) {
    return postTelemetry({ ...pkt, is_alert: true });
  }

  async function ackAlert(alertId, responder) {
    if (backendMode === 'backend') {
      const r = await fetch(`/api/v1/alerts/${alertId}/ack`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ responder }),
      });
      if (r.ok) return await r.json();
    }
    const st = loadLocal();
    const a = st.alerts.find((x) => x.id === alertId);
    if (a) {
      a.status = 'ACKNOWLEDGED';
      a.acknowledged_by = responder;
      a.acknowledged_at = nowIso();
      st.audit_log.unshift({
        id: st.next_audit_id++,
        timestamp: a.acknowledged_at,
        event_type: 'ALERT_ACKNOWLEDGED',
        detail: `Alert #${a.id} acknowledged by ${responder}`,
      });
      saveLocal(st);
    }
    return { ok: true, alert: a };
  }

  async function resolveAlert(alertId, note) {
    if (backendMode === 'backend') {
      const r = await fetch(`/api/v1/alerts/${alertId}/resolve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ note }),
      });
      if (r.ok) return await r.json();
    }
    const st = loadLocal();
    const a = st.alerts.find((x) => x.id === alertId);
    if (a) {
      a.status = 'RESOLVED';
      a.resolved_at = nowIso();
      st.audit_log.unshift({
        id: st.next_audit_id++,
        timestamp: a.resolved_at,
        event_type: 'ALERT_RESOLVED',
        detail: `Alert #${a.id} resolved (${note || 'Closed'})`,
      });
      saveLocal(st);
    }
    return { ok: true, alert: a };
  }

  function exportCsv() {
    if (backendMode === 'backend') {
      window.location.href = '/api/v1/export/bench.csv';
      return;
    }
    const st = loadLocal();
    const cols = ['id', 'received_at', 'device_id', 'hr_bpm', 'spo2_pct', 'temp_c', 'accel_mag_g', 'sqi', 'battery_pct', 'lat', 'lon', 'link_type'];
    const lines = [cols.join(',')];
    for (const r of st.telemetry_history) {
      lines.push(cols.map((c) => (r[c] ?? '')).join(','));
    }
    const blob = new Blob([lines.join('\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'pulselink360_bench_log.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  global.PulseLinkEngine = {
    getStatus,
    postTelemetry,
    createAlert,
    ackAlert,
    resolveAlert,
    exportCsv,
    onSync: (cb) => {
      if (bc) bc.onmessage = cb;
    },
  };
})(window);
