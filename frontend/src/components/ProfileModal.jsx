import React, { useState } from 'react';

export default function ProfileModal({ profile, onSave, onClose }) {
  const [name, setName] = useState(profile?.name || '');
  const [rollNo, setRollNo] = useState(profile?.roll_no || '');
  const [saving, setSaving] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await onSave({
        name: name.trim() || 'Guest Student',
        roll_no: rollNo.trim().toUpperCase(),
      });
      onClose();
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div className="modal-card" onClick={(e) => e.stopPropagation()}>
        <h3>Student Profile (Optional)</h3>
        <p style={{ fontSize: 13.5, color: 'var(--text-secondary)', margin: '0 0 18px' }}>
          No login required! Add your name or JNTU roll number so your quiz scores and AI
          summaries are tagged cleanly on the dashboard.
        </p>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label htmlFor="stu-name">Full Name</label>
            <input
              id="stu-name"
              className="form-control"
              placeholder="e.g., Priya Sharma"
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>

          <div className="form-group">
            <label htmlFor="stu-roll">Roll Number (Optional)</label>
            <input
              id="stu-roll"
              className="form-control"
              placeholder="e.g., 22WJ1A0542"
              value={rollNo}
              onChange={(e) => setRollNo(e.target.value)}
            />
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
            <button type="button" className="btn btn-outline" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-amber" disabled={saving}>
              {saving ? 'Saving...' : 'Save Profile'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
