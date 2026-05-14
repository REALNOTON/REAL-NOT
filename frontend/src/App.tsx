import { useEffect, useState } from 'react';
import { EvidenceCard } from './components/EvidenceCard';
import { EstimateBars } from './components/EstimateBars';
import { api, Match } from './lib/api';

type View = 'home' | 'upload' | 'board' | 'pending' | 'methodology' | 'match';

export default function App() {
  const [view, setView] = useState<View>('home');
  const [matches, setMatches] = useState<Match[]>([]);
  const [active, setActive] = useState<Match | null>(null);
  const [error, setError] = useState('');

  async function loadBoard(target: View = 'board') {
    setError('');
    try {
      const data = target === 'pending' ? await api.getPending() : await api.getBoard();
      setMatches(data);
      setView(target);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'API unavailable');
    }
  }

  async function openMatch(match: Match) {
    const data = await api.getMatch(match.id);
    setActive(data);
    setView('match');
  }

  return (
    <main>
      <nav className="topbar">
        <button className="brand" onClick={() => setView('home')}>REAL/NOT</button>
        <button onClick={() => setView('upload')}>Upload</button>
        <button onClick={() => loadBoard('board')}>Evening Board</button>
        <button onClick={() => loadBoard('pending')}>Pending Pool</button>
        <button onClick={() => setView('methodology')}>Methodology</button>
      </nav>
      {error && <div className="error">{error}</div>}
      {view === 'home' && <Home onUpload={() => setView('upload')} onBoard={() => loadBoard('board')} />}
      {view === 'upload' && <Upload onComplete={(match) => { setActive(match); setView('match'); }} />}
      {(view === 'board' || view === 'pending') && <Board title={view === 'pending' ? 'Pending Pool' : 'Evening Board'} matches={matches} onOpen={openMatch} />}
      {view === 'match' && active && <MatchDetail match={active} refresh={async () => setActive(await api.getMatch(active.id))} />}
      {view === 'methodology' && <Methodology />}
    </main>
  );
}

function Home({ onUpload, onBoard }: { onUpload: () => void; onBoard: () => void }) {
  return <section className="hero">
    <p className="eyebrow">Human. AI. Hybrid.</p>
    <h1>REAL/NOT</h1>
    <h2>Know your lobby.</h2>
    <p>Upload match evidence, join a room, and see a probabilistic community estimate of who was really in your lobby.</p>
    <div className="actions"><button onClick={onUpload}>Analyze a Match</button><button className="ghost" onClick={onBoard}>View Evening Board</button></div>
    <div className="steps"><span>1. Upload evidence</span><span>2. Find a match room</span><span>3. Improve the estimate</span></div>
    <p className="disclaimer">Independent community analysis. No private server access. No API bypass. No official bot counts.</p>
  </section>;
}

function Upload({ onComplete }: { onComplete: (match: Match) => void }) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError('');
    try {
      const form = new FormData(event.currentTarget);
      const result = await api.uploadAndAnalyze(form);
      onComplete(result.match);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setBusy(false);
    }
  }

  return <section className="panel wide">
    <h1>Upload Match Evidence</h1>
    <p className="muted">Mock OCR is active. Results are placeholder estimates until real OCR is connected.</p>
    <form className="form-grid" onSubmit={submit}>
      <label className="file-input">Screenshots<input name="files" type="file" multiple required /></label>
      <input name="game" defaultValue="Warzone" placeholder="Game" />
      <input name="game_mode" defaultValue="Battle Royale" placeholder="Mode" />
      <input name="map_name" defaultValue="Rebirth" placeholder="Map" />
      <input name="platform" defaultValue="PC" placeholder="Platform" />
      <input name="region" defaultValue="EU" placeholder="Region" />
      <input name="match_started_at" type="datetime-local" />
      <input name="lobby_capacity" type="number" defaultValue="100" min="1" />
      <textarea name="user_claimed_names" placeholder="Names you definitely saw, comma-separated" />
      <button disabled={busy}>{busy ? 'Analyzing...' : 'Upload & Analyze'}</button>
    </form>
    {error && <p className="error">{error}</p>}
  </section>;
}

function Board({ title, matches, onOpen }: { title: string; matches: Match[]; onOpen: (match: Match) => void }) {
  return <section className="panel wide"><h1>{title}</h1><div className="cards">
    {matches.length === 0 && <p className="muted">No match rooms yet.</p>}
    {matches.map(match => <button className="match-card" key={match.id} onClick={() => onOpen(match)}>
      <strong>{match.room_code}</strong><span>{match.map_name} | {match.game_mode} | {match.region}</span><span>{Math.round(match.confidence_score * 100)}% confidence | {match.status}</span>
    </button>)}
  </div></section>;
}

function MatchDetail({ match, refresh }: { match: Match; refresh: () => Promise<void> }) {
  const [prompt, setPrompt] = useState('');
  async function vote(value: boolean) { await api.voteMatch(match.id, value); await refresh(); }
  async function loadPrompt() { setPrompt((await api.getPrompt(match.id, 'en')).prompt); }
  return <section className="match-detail">
    <header className="room-header"><div><p className="eyebrow">Match Room</p><h1>{match.room_code}</h1><p>{match.game} | {match.game_mode} | {match.map_name} | {match.region}</p></div><button onClick={() => navigator.clipboard?.writeText(match.room_code)}>Copy Code</button></header>
    <EstimateBars match={match} />
    <div className="panel"><h2>Community Correlation</h2><button onClick={() => vote(true)}>I was in this match</button><button className="ghost" onClick={() => vote(false)}>Different match</button><p>{match.same_match_votes} same-match votes | {match.different_match_votes} disputes</p></div>
    <div className="panel"><h2>Prompt Generator</h2><button onClick={loadPrompt}>Generate Prompt</button>{prompt && <pre>{prompt}</pre>}</div>
    <div className="evidence-grid">{match.evidence?.map(item => <EvidenceCard key={item.id} item={item} />)}</div>
  </section>;
}

function Methodology() {
  const [data, setData] = useState<unknown>(null);
  useEffect(() => { api.getMethodology().then(setData).catch(() => setData(null)); }, []);
  return <section className="panel wide"><h1>Methodology</h1><p>REAL/NOT groups voluntary uploads into match rooms and estimates confirmed humans, probable humans, unknown slots, and suspected bot-like slots.</p><p>It cannot access private servers, bypass APIs, read game memory, or provide official bot counts.</p><pre>{JSON.stringify(data, null, 2)}</pre></section>;
}
