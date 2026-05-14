const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }
  return response.json();
}

export type Match = {
  id: string;
  room_code: string;
  status: string;
  game: string;
  game_mode: string;
  map_name: string;
  platform: string;
  region: string;
  match_started_at?: string;
  lobby_capacity: number;
  estimated_confirmed_humans: number;
  estimated_probable_humans: number;
  estimated_unknown: number;
  estimated_suspected_bots: number;
  confidence_score: number;
  same_match_votes: number;
  different_match_votes: number;
  upload_count: number;
  evidence?: Evidence[];
};

export type Evidence = {
  id: string;
  image_type: string;
  extracted_names: string[];
  placement?: number;
  kills: number[];
  is_victory: boolean;
  confidence: number;
  raw_ocr_text: string;
  warnings: string[];
};

export const api = {
  health: () => request('/health'),
  listMatches: () => request<Match[]>('/matches'),
  getBoard: () => request<Match[]>('/match-rooms/board'),
  getPending: () => request<Match[]>('/pending'),
  getMatch: (id: string) => request<Match>(`/matches/${id}`),
  getMatchRoom: (roomCode: string) => request<Match>(`/match-rooms/${roomCode}`),
  uploadAndAnalyze: (data: FormData) => request<{ match: Match; room_code: string; upload_ids: string[] }>('/uploads/analyze', { method: 'POST', body: data }),
  voteMatch: (matchId: string, vote: boolean, reason?: string) => request(`/matches/${matchId}/votes`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ vote, reason })
  }),
  getPrompt: (matchId: string, language = 'en') => request<{ prompt: string }>(`/matches/${matchId}/prompt?language=${language}`),
  getMethodology: () => request('/methodology')
};
