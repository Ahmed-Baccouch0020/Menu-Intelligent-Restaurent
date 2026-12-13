const $ = id => document.getElementById(id);
let history = [];   // la conversation

// Ajouter une bulle dans la page
function bubble(text, kind) {
  const el = document.createElement('article');
  el.className = kind;
  el.textContent = text;
  $('messages').appendChild(el);
  $('messages').scrollTop = $('messages').scrollHeight;
  return el;
}

// Vérifier le serveur au démarrage
async function check() {
  try {
    const r = await fetch('/api/health');
    const d = await r.json();
    $('status').textContent = d.configured ? '● Connecté' : '⚠ Clés API manquantes';
  } catch {
    $('status').textContent = '● Serveur hors ligne';
  }
}
check();

// Envoyer le message du client
$('chatForm').addEventListener('submit', async e => {
  e.preventDefault();
  const message = $('message').value.trim();
  if (!message || $('send').disabled) return;

  bubble(message, 'user');
  $('message').value = '';
  $('send').disabled = true;
  const pending = bubble('...', 'bot');

  try {
    const headers = { 'Content-Type': 'application/json' };
    const token = $('token').value.trim();
    if (token) headers.Authorization = `Bearer ${token}`;

    const r = await fetch('/api/chat', {
      method: 'POST',
      headers,
      body: JSON.stringify({ message, history: history.slice(-8) })
    });
    const d = await r.json();
    if (!r.ok) throw new Error(d.detail || 'Erreur');

    pending.textContent = d.answer;
    history.push({ role: 'user', content: message },
                 { role: 'assistant', content: d.answer });
  } catch (err) {
    pending.textContent = 'Erreur : ' + err.message;
  } finally {
    $('send').disabled = false;
    $('messages').scrollTop = $('messages').scrollHeight;
  }
});

// Touche Entrée = envoyer (Maj+Entrée = nouvelle ligne)
$('message').addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    $('chatForm').requestSubmit();
  }
});