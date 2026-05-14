import type { Evidence } from '../lib/api';

export function EvidenceCard({ item }: { item: Evidence }) {
  return (
    <article className="evidence-card">
      <div className="panel-head"><span>{item.image_type}</span><strong>{Math.round(item.confidence * 100)}% OCR</strong></div>
      {item.warnings?.includes('MOCK_OCR_ONLY') && <p className="warning">MOCK_OCR_ONLY: this is placeholder analysis.</p>}
      <p>Names: {item.extracted_names.join(', ') || 'None'}</p>
      <p>Placement: {item.placement ?? 'Unknown'} | Kills: {item.kills.join(', ') || 'Unknown'}</p>
      <details><summary>Raw OCR</summary><pre>{item.raw_ocr_text}</pre></details>
    </article>
  );
}
