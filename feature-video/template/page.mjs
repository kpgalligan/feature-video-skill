// What happens on the filmed page. references/page.md in the skill has every option and event.
// Delete this file and sample.html when the story has no page beats.
export default {
  file: 'sample.html', // or url: 'http://localhost:3000'
  events: (at) => [
    [at.cue('page', 0, -0.3), 'move', { text: 'Publish' }, 0.8],
    [at.cue('page', 1, 0.1), 'click'],
    [at.cue('page', 2, 0.2), 'move', { sel: '#status' }, 0.7],
  ],
};
