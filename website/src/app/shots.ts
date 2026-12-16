import s01 from "@/assets/clips/01.jpg";
import s02 from "@/assets/clips/02.jpg";
import s03 from "@/assets/clips/03.jpg";
import s04 from "@/assets/clips/04.jpg";
import s05 from "@/assets/clips/05.jpg";
import s06 from "@/assets/clips/06.jpg";

/**
 * Recorded play, cut from the trailer's source clips (Saved/Trailer/clips: 02_halfway, Ch03_02_phone, Ch13_15_line,
 * n02_booth, Ch02_05_line, vo_cd7bbd54). Each still is a frame of its own clip, so the poster matches the loop.
 * The home page's gallery (screens.tsx) shows them; the world page's Part 05 plays them behind its readings
 * (world/inspiration.tsx). A plain module, not screens.tsx, so a server component can read it.
 * To swap one: replace public/screens/NN.mp4 and src/assets/clips/NN.jpg, then fix its alt text and caption.
 */
export const SHOTS = [
  { still: s01, alt: "An old woman at her bathroom mirror, holding her phone out in both hands, her message to Rhea half typed beside her", caption: "Prologue, 21:52. Her last message types itself, slowing as her hand fails." },
  { still: s02, alt: "Rhea standing in the ambulance cab at night, a prompt to hold Backspace beside her", caption: "Rhea and the message she says she never saw." },
  { still: s03, alt: "Vance across a table from Rhea, his line about Fidelity in subtitles", caption: "Vance names Fidelity." },
  { still: s04, alt: "The Night Desk at booth 14: a clip’s transcript above the family’s interview, with Consistent and Inconsistent buttons", caption: "The Night Desk, clip 6 of 40." },
  { still: s05, alt: "Leo and Julian in Leo’s kitchen, with the choice to accept it, refuse it or say nothing", caption: "Leo’s Farewell Session card." },
  { still: s06, alt: "A getai stage in an estate car park over rows of red plastic chairs, with the choice to take a front-row chair", caption: "At the getai, Julian can take a front-row chair." },
].map((s, i) => ({ ...s, video: `/screens/${String(i + 1).padStart(2, "0")}.mp4` }));
