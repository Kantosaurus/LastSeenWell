/* The story tree under "Every decision affects the other two.": three lives across the month's 22 chapters
   (design/gameplan/Story.md, "The story, chapter by chapter"), the moments where one life reaches into another,
   the climax where they meet, and the five endings. story.tsx draws it in on scroll. */

type Lane = 0 | 1 | 2; // Rhea, Julian, Vance
const NAMES = ["Rhea", "Julian", "Vance"];
const LANE_Y = [150, 300, 450];
const MID = 300;
const ch = (c: number) => 160 + ((c - 1) * 1100) / 21;
const KNOT = ch(22); // Day 30: the three lives end in one place, then the endings branch
const MERGE = ch(19.5); // where Rhea's and Vance's lines start bending in towards Return Night
const ENDINGS = [120, 210, 300, 390, 480];
const END_X = 1470;

// One life reaching into another: [from chapter, lane, to chapter, lane]. Each crossing runs over a chapter or
// more so it reads as a thread between lives, not a step.
const LINKS: [number, Lane, number, Lane][] = [
  [3, 0, 8, 2],     // Rhea's report on the Doyle call lands on Vance's desk
  [4, 2, 6, 1],     // 08:14: Vance's batch flags Julian; the appeal desk tells him so
  [9, 1, 11, 2],    // the night desk: Julian and Vance in the pantry
  [10, 2, 12.5, 0], // row 19 is Rhea's mother; one mug the next morning
  [12, 2, 14, 1],   // the badge on the counter, then the theft
  [13, 0, 15.5, 2], // Rhea meets Vance at her door
  [16, 1, 18, 2],   // St Anne's: Julian brings Vance the key
  [18, 0, 20, 1],   // Rhea treats Julian on the platform
];

const bend = (x0: number, y0: number, x1: number, y1: number) => `C${(x0 + x1) / 2} ${y0} ${(x0 + x1) / 2} ${y1} ${x1} ${y1}`;
const curve = (x0: number, y0: number, x1: number, y1: number) => `M${x0} ${y0}` + bend(x0, y0, x1, y1);
const lane = (l: Lane) =>
  l === 1 ? `M${ch(1)} ${MID}H${KNOT}` : `M${ch(1)} ${LANE_Y[l]}H${MERGE}` + bend(MERGE, LANE_Y[l], KNOT, MID);
const at = (x: number) => ((x - ch(1)) / (END_X - ch(1))).toFixed(3); // 0-1 along the month, for the scroll

/** The tree as SVG; `vertical` swaps the axes for phones. Every mark carries data-at so it appears as the lanes
 *  reach it. */
export function StoryTree({ vertical = false }: { vertical?: boolean }) {
  return (
    <svg
      className={`story-tree ${vertical ? "story-tree-v" : "story-tree-h"}`}
      viewBox={vertical ? "0 0 600 1600" : "0 0 1600 600"}
      aria-hidden
    >
      <g transform={vertical ? "matrix(0 1 1 0 0 0)" : undefined}>
        {([0, 1, 2] as Lane[]).map((l) => (
          <path key={l} className="tree-lane" d={lane(l)} pathLength={1} data-at="0" />
        ))}
        {LINKS.map(([c0, l0, c1, l1]) => (
          <path key={`${c0}-${l0}`} className="tree-link" d={curve(ch(c0), LANE_Y[l0], ch(c1), LANE_Y[l1])} pathLength={1} data-at={at(ch(c0))} />
        ))}
        {LINKS.flatMap(([c0, l0, c1, l1]) => [
          <circle key={`a${c0}-${l0}`} className="tree-dot" cx={ch(c0)} cy={LANE_Y[l0]} r={4.5} data-at={at(ch(c0))} />,
          <circle key={`b${c0}-${l0}`} className="tree-dot" cx={ch(c1)} cy={LANE_Y[l1]} r={4.5} data-at={at(ch(c1))} />,
        ])}
        {ENDINGS.map((y) => (
          <path key={y} className="tree-end" d={curve(KNOT, MID, END_X, y)} pathLength={1} data-at={at(KNOT)} />
        ))}
        <circle className="tree-dot" cx={KNOT} cy={MID} r={7} data-at={at(KNOT)} />
        {ENDINGS.map((y) => (
          <circle key={y} className="tree-ending" cx={END_X} cy={y} r={8} data-at="0.95" />
        ))}
      </g>
      {/* Labels stay upright, so they sit outside the swapped group. */}
      <g className="tree-label" fontSize={vertical ? 30 : 22}>
        {NAMES.map((n, l) =>
          vertical
            ? <text key={n} x={LANE_Y[l]} y={110} textAnchor="middle">{n}</text>
            : <text key={n} x={ch(1) - 24} y={LANE_Y[l] + 7} textAnchor="end">{n}</text>,
        )}
        {vertical ? (
          <>
            <text x={45} y={ch(1) + 10}>Day 1</text>
            <text x={45} y={KNOT + 10}>Day 30</text>
            <text x={MID} y={1575} textAnchor="middle">Five endings</text>
          </>
        ) : (
          <>
            <text x={ch(1)} y={560} textAnchor="middle">Day 1</text>
            <text x={KNOT} y={560} textAnchor="middle">Day 30</text>
            <text x={END_X} y={560} textAnchor="middle">Five endings</text>
          </>
        )}
      </g>
    </svg>
  );
}
