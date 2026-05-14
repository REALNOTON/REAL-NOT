import type { Match } from '../lib/api';

const segments = [
  ['Confirmed', 'estimated_confirmed_humans', 'confirmed'],
  ['Probable', 'estimated_probable_humans', 'probable'],
  ['Unknown', 'estimated_unknown', 'unknown'],
  ['Bot-like', 'estimated_suspected_bots', 'suspected']
] as const;

export function EstimateBars({ match }: { match: Match }) {
  return (
    <div className="panel">
      <div className="panel-head">
        <span>Lobby Estimate</span>
        <strong>{Math.round(match.confidence_score * 100)}% confidence</strong>
      </div>
      <div className="stacked-bar">
        {segments.map(([label, key, className]) => {
          const value = Number(match[key]);
          const width = Math.max(4, (value / Math.max(match.lobby_capacity, 1)) * 100);
          return <span key={key} className={className} style={{ width: `${width}%` }} title={`${label}: ${value}`} />;
        })}
      </div>
      <div className="metric-grid">
        {segments.map(([label, key, className]) => <div className="metric" key={key}><span className={className}>{label}</span><strong>{match[key]}</strong></div>)}
      </div>
    </div>
  );
}
