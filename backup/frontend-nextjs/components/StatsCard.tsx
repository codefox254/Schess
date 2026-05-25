import React from 'react';

interface StatsCardProps {
  title: string;
  value: string;
  icon: React.ReactNode;
  iconColor?: string;
}

const StatsCard: React.FC<StatsCardProps> = ({ title, value, icon, iconColor }) => (
  <div style={{ background: '#fff', borderRadius: 8, padding: 16, display: 'flex', alignItems: 'center', boxShadow: '0 1px 4px rgba(0,0,0,0.06)' }}>
    <div style={{ background: iconColor ? iconColor + '22' : '#eee', borderRadius: 12, padding: 12, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      {icon}
    </div>
    <div style={{ marginLeft: 12 }}>
      <div style={{ color: '#888', fontSize: 14 }}>{title}</div>
      <div style={{ fontWeight: 700, fontSize: 20 }}>{value}</div>
    </div>
  </div>
);

export default StatsCard;
