import type { RenderTextAlign } from "@/typography/renderStyle";

/** Persian half-space. Words such as می‌خواهم must keep this character. */
export const ZWNJ = "\u200c";

export const VAZIRMATN_FAMILY = "Vazirmatn";
export const LALEZAR_FAMILY = "Lalezar";

export const BUNDLED_RENDER_FONT_FAMILIES = [
  VAZIRMATN_FAMILY,
  LALEZAR_FAMILY,
] as const;

const RTL_LANGUAGE = /^(?:fa|ar)(?:-|$)/u;
const ARABIC_SCRIPT = /\p{Script=Arabic}/u;

export const isRtlLanguage = (
  language: string | null | undefined,
): boolean => {
  const normalized = language?.trim().toLowerCase().replace(/_/gu, "-") ?? "";
  return RTL_LANGUAGE.test(normalized);
};

export const isPersianLanguage = (
  language: string | null | undefined,
): boolean => {
  const normalized = language?.trim().toLowerCase().replace(/_/gu, "-") ?? "";
  return normalized === "fa" || normalized.startsWith("fa-");
};

export const textUsesArabicScript = (text: string): boolean =>
  ARABIC_SCRIPT.test(text);

/**
 * Paragraph direction for typesetting. Persian and Arabic targets are RTL
 * even when a bubble is only a number or a Latin name. Arabic-script text
 * is RTL even if the language tag was left on a Latin default.
 */
export const usesRtlLayout = (
  text: string,
  language?: string | null,
): boolean => isRtlLanguage(language) || textUsesArabicScript(text);

/** Hyphenation must not cut an Arabic-script word or a ZWNJ half-space. */
export const isUnbreakableRtlToken = (token: string): boolean =>
  token.includes(ZWNJ) || textUsesArabicScript(token);

/**
 * Comic bubbles centre or right-align RTL. A stored "left" is the LTR start
 * edge, which is the right edge once the paragraph is RTL.
 */
export const rtlAlignment = (alignment: RenderTextAlign): RenderTextAlign =>
  alignment === "left" ? "right" : alignment;

export const applyCanvasDirection = (
  ctx: CanvasRenderingContext2D,
  direction: "ltr" | "rtl",
): void => {
  try {
    ctx.direction = direction;
  } catch {
    // Test doubles sometimes omit the canvas direction setter.
  }
};
