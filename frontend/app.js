const boardEl = document.querySelector('#board');
const statusEl = document.querySelector('#status');
const stepsEl = document.querySelector('#steps');
const summaryEl = document.querySelector('#summary');
const buttons = Object.fromEntries(['save','generate','clear','solve','verify','reset'].map(id => [id, document.getElementById(id)]));
let puzzle = null;
let busy = false;
const cells = [];
for (let r = 0; r < 9; r++) {
  cells[r] = [];
  for (let c = 0; c < 9; c++) {
    const input = document.createElement('input');
    input.type = 'text'; input.inputMode = 'numeric'; input.maxLength = 1;
    input.setAttribute('aria-label', `Row ${r + 1}, column ${c + 1}`);
    if (r === 2 || r === 5) input.classList.add('box-bottom');
    input.addEventListener('input', () => { input.value = input.value.replace(/[^1-9]/g, ''); });
    boardEl.append(input); cells[r][c] = input;
  }
}
function readBoard() { return cells.map(row => row.map(cell => Number(cell.value) || 0)); }
function writeBoard(board) { board.forEach((row,r) => row.forEach((value,c) => { cells[r][c].value = value || ''; })); }
function setStatus(message, error = false) { statusEl.textContent = message; statusEl.classList.toggle('error', error); }
function clearSteps() { stepsEl.replaceChildren(); summaryEl.textContent = 'Your solving steps will appear here.'; }
function updateControls() {
  for (const id of ['solve','verify','reset']) buttons[id].disabled = busy || !puzzle;
  for (const id of ['save','generate','clear']) buttons[id].disabled = busy;
  document.getElementById('mode').textContent = puzzle ? 'PUZZLE SAVED' : 'EDITING CLUES';
  cells.forEach((row,r) => row.forEach((cell,c) => { const clue = !!puzzle?.[r][c]; cell.readOnly = clue; cell.classList.toggle('clue', clue); }));
}
async function request(path, data = {}) {
  const response = await fetch(`/api/${path}`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
  const body = await response.json();
  if (!response.ok) throw new Error(typeof body.detail === 'string' ? body.detail : 'Please check the board and try again.');
  return body;
}
async function run(action) {
  busy = true; updateControls();
  try { await action(); } catch (error) { setStatus(error.message || 'Could not contact the server.', true); }
  finally { busy = false; updateControls(); }
}
buttons.save.onclick = () => run(async () => {
  const proposed = readBoard();
  // The solve endpoint checks clue validity; solving also detects unsolvable puzzles.
  setStatus('Checking the puzzle…');
  const result = await request('solve', {puzzle: proposed});
  if (!result.solved) { setStatus('These clues have no solution. Adjust them and try again.', true); return; }
  puzzle = proposed; clearSteps(); setStatus('Puzzle saved. Fill empty cells, solve it, or verify your answer.');
});
buttons.generate.onclick = () => run(async () => {
  setStatus('Generating a puzzle…');
  const result = await request('generate'); puzzle = result.puzzle; writeBoard(puzzle); clearSteps();
  setStatus(`Puzzle generated with ${result.clues} clues and one solution.`);
});
buttons.clear.onclick = () => { puzzle = null; writeBoard(Array.from({length:9}, () => Array(9).fill(0))); clearSteps(); updateControls(); setStatus('Enter a puzzle or generate one to begin.'); };
buttons.reset.onclick = () => { writeBoard(puzzle); clearSteps(); setStatus('Board reset to the saved clues.'); };
buttons.solve.onclick = () => run(async () => {
  setStatus('Solving…'); const result = await request('solve', {puzzle}); clearSteps();
  if (!result.solved) { setStatus('No solution exists for this puzzle.', true); return; }
  writeBoard(result.board);
  const counts = {deduction:0, guess:0, backtrack:0};
  for (const step of result.steps) {
    counts[step.action]++; const li = document.createElement('li');
    const label = document.createElement('strong'); label.textContent = `${step.action} · depth ${step.depth}: `;
    li.append(label, document.createTextNode(step.reason)); stepsEl.append(li);
  }
  summaryEl.textContent = `${counts.deduction} deductions · ${counts.guess} guesses · ${counts.backtrack} backtracks`;
  setStatus('Solution found. The notebook includes moves from failed branches.');
});
buttons.verify.onclick = () => run(async () => {
  const result = await request('verify', {puzzle, solution:readBoard()}); setStatus(result.message, !result.valid);
});
updateControls();
