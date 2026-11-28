import lalezarUrl from "../assets/fonts/persian/Lalezar-Regular.ttf";
import vazirmatnUrl from "../assets/fonts/persian/Vazirmatn-Regular.ttf";
import { LALEZAR_FAMILY, VAZIRMATN_FAMILY } from "../utils/rtlText";

const BUNDLED_RENDER_FONTS = [
  { family: VAZIRMATN_FAMILY, url: vazirmatnUrl },
  { family: LALEZAR_FAMILY, url: lalezarUrl },
] as const;

let registered = false;

/** Registers the OFL Persian faces with the document so canvas and CSS can shape them. */
export const registerBundledRenderFonts = (): void => {
  if (registered) return;
  if (typeof document === "undefined" || typeof FontFace === "undefined") return;
  if (!("fonts" in document)) return;
  registered = true;
  for (const font of BUNDLED_RENDER_FONTS) {
    const face = new FontFace(font.family, `url(${font.url})`);
    document.fonts.add(face);
    void face.load().catch(() => undefined);
  }
};
