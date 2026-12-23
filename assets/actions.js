// What the numbered frames of a Hanami Shimeji pack (shime1.png ... shime46.png) do, as playable actions.
// Mirrors Hanami's own tables: ShimejiFrames.cs (Shimeji-ee's default actions), the custom animations every
// Hanami Shimeji pack declares in hanami-pet.json (sleep, wave, fidgets, sit-on-edge, jump, climbing) and
// HanamiFrames.cs, which since Hanami commit c50f6d8 gives the remaining frames their meaning (15-17 and 27-28,
// 34-39, 43-44), so all 46 frames are used. A "tick" is 1/25 s (40 ms).
// Each step is [frame, ticks, vx, vy]; vx/vy are the pixels moved per tick for a pet facing left.
// `mirror: true` marks frames that are drawn facing right (Hanami flips them when the pet faces left).
(() => {
  const TICK_MS = 40;
  const seq = (...steps) => steps.map(([frame, ticks, vx = 0, vy = 0]) => ({ frame, ticks, vx, vy }));
  const gait = (ticks, vx) => seq([1, ticks, vx], [2, ticks, vx], [1, ticks, vx], [3, ticks, vx]);
  const hold = (frame, ticks = 25) => seq([frame, ticks]);

  const GROUPS = [
    {
      id: 'moving', label: 'Standing and moving',
      actions: [
        { id: 'stand', label: 'Stand', steps: hold(1, 250) },
        { id: 'walk', label: 'Walk', steps: gait(6, -2) },
        { id: 'run', label: 'Run', steps: gait(2, -4) },
        { id: 'dash', label: 'Dash', steps: seq([42, 10], [43, 20, -8]), extra: true, note: 'crouches, then shoots off' },
        { id: 'carry', label: 'Carry', steps: seq([34, 8, -2], [35, 8, -2]), extra: true, note: 'trots along with a parcel' },
      ],
    },
    {
      id: 'sitting', label: 'Sitting',
      actions: [
        { id: 'sit', label: 'Sit', steps: hold(11, 250) },
        { id: 'lookup', label: 'Look up', steps: hold(26, 250) },
        { id: 'sitidle1', label: 'Sit, arms crossed', steps: hold(27, 75), extra: true, note: 'sits grumpily' },
        { id: 'sitidle2', label: 'Sit, swing leg', steps: hold(28, 75), extra: true, note: 'sits swinging a leg' },
        { id: 'edge', label: 'Sit on edge', steps: seq([30, 20], [31, 5], [32, 15], [31, 5], [33, 15]), note: 'legs dangling over a window edge' },
      ],
    },
    {
      id: 'lying', label: 'Lying down',
      actions: [
        { id: 'sprawl', label: 'Lie down', steps: hold(21, 250) },
        { id: 'creep', label: 'Creep', steps: seq([20, 28], [20, 4, -2], [21, 4, -2], [21, 4, -1], [21, 24]), extra: true, note: 'crawls along on its belly' },
        { id: 'flop', label: 'Flop', steps: seq([38, 40], [39, 60]), extra: true, note: 'flat on its face, then on its back' },
        { id: 'sleep', label: 'Sleep', steps: hold(45, 250) },
      ],
    },
    {
      id: 'air', label: 'In the air',
      actions: [
        { id: 'jump', label: 'Jump', steps: hold(22, 250) },
        { id: 'fall', label: 'Fall', steps: hold(4, 250) },
        { id: 'bounce', label: 'Bounce', steps: seq([18, 4], [19, 4]) },
      ],
    },
    {
      id: 'held', label: 'Picked up',
      actions: [
        { id: 'struggle', label: 'Struggle', steps: seq([5, 5], [6, 5], [5, 5], [6, 5], [5, 50], [5, 5], [6, 5], [5, 5], [6, 5], [5, 5], [6, 5], [5, 100]), describeSeconds: 0.8, note: 'held still; Hanami shows frame 5 where the standing frame 1 would be' },
        { id: 'swing', label: 'Swing', steps: seq([9, 7], [7, 7], [5, 7], [8, 7], [10, 7], [8, 7], [5, 7], [7, 7]), note: 'while dragged, Hanami picks the frame by how far the body trails the cursor (9, 7, 5, 8, 10)' },
      ],
    },
    {
      id: 'climb', label: 'Walls and ceilings',
      actions: [
        { id: 'grabwall', label: 'Grab wall', steps: hold(13, 250) },
        { id: 'climbup', label: 'Climb up', steps: seq([14, 16], [14, 4, 0, -1], [12, 4, 0, -1], [13, 4, 0, -1], [13, 16], [13, 4, 0, -2], [12, 4, 0, -2], [14, 4, 0, -2]) },
        { id: 'climbdown', label: 'Climb down', steps: seq([14, 16], [14, 4, 0, 2], [12, 4, 0, 2], [13, 4, 0, 2], [13, 16], [13, 4, 0, 1], [12, 4, 0, 1], [14, 4, 0, 1]) },
        { id: 'walllook', label: 'Look around', steps: seq([13, 25], [15, 50]), note: 'holds on to the wall and looks round' },
        { id: 'wallslide', label: 'Slide down', steps: seq([16, 10, 0, 3]), note: 'slides down the wall' },
        { id: 'wallleap', label: 'Leap off', steps: hold(17, 250), note: 'lets go of the wall' },
        { id: 'pullup', label: 'Pull up', steps: seq([36, 20], [37, 10], [37, 10]), mirror: true, note: 'pulls itself up over the top edge of a window' },
        { id: 'grabceiling', label: 'Grab ceiling', steps: hold(23, 250) },
        { id: 'climbceiling', label: 'Climb ceiling', steps: seq([25, 16], [25, 4, -1], [23, 4, -1], [24, 4, -1], [24, 16], [24, 4, -2], [23, 4, -2], [25, 4, -2]) },
      ],
    },
    {
      id: 'tricks', label: 'Tricks and fidgets',
      actions: [
        { id: 'wave', label: 'Wave', steps: hold(29), extra: true, note: 'also answers some clicks' },
        { id: 'fidget1', label: 'Fidget 1', steps: hold(40), extra: true },
        { id: 'fidget2', label: 'Fidget 2', steps: hold(41, 20), extra: true },
        { id: 'fidget3', label: 'Fidget 3', steps: hold(42), extra: true },
        { id: 'fidget4', label: 'Fidget 4', steps: hold(46), extra: true },
        { id: 'fidget5', label: 'Fidget 5', steps: hold(44, 50), extra: true, note: 'head tilted, or showing something off' },
      ],
    },
  ];

  // Prepare totals and the set of frames each action needs.
  const all = [];
  for (const group of GROUPS) {
    for (const action of group.actions) {
      action.group = group.id;
      action.mirror = Boolean(action.mirror);
      action.frames = [...new Set(action.steps.map((s) => s.frame))];
      action.totalTicks = action.steps.reduce((sum, s) => sum + s.ticks, 0);
      action.animated = action.steps.length > 1;
      action.moving = action.steps.some((s) => s.vx || s.vy);
      action.extra = Boolean(action.extra);
      // Hanami plays a floor extra in whole rounds for at least 2 s (4 s when it walks), see PetBrain.PlayExtra.
      action.playTicks = action.extra ? action.totalTicks * Math.ceil((action.moving ? 100 : 50) / action.totalTicks) : 0;
      all.push(action);
    }
  }

  const actionsUsingFrame = (n) => all.filter((a) => a.frames.includes(n)).map((a) => a.label);

  window.HS.actions = { TICK_MS, groups: GROUPS, all, actionsUsingFrame };
})();
