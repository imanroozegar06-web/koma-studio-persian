import { describe, expect, it } from "vitest";

import { applyRenderDefaultsToRegion } from "@/utils/dashboard.region.utils";
import {
  getWordBreakOffsets,
  wrapParagraphGreedy,
} from "@/utils/renderText.hyphenation";
import type { TextMeasurer } from "@/utils/renderText.hyphenation";
import { segmentText } from "@/utils/renderText.unicode";
import {
  isPersianLanguage,
  isUnbreakableRtlToken,
  rtlAlignment,
  usesRtlLayout,
  ZWNJ,
} from "@/utils/rtlText";
import { DEFAULT_RENDER_STYLE } from "@/constants/dashboard.constants";
import type { AioTextRegion } from "@/types/dashboard.types";

const measure: TextMeasurer = {
  measureText: (text) => ({ width: segmentText(text).length }),
};

const region = (overrides: Partial<AioTextRegion> = {}): AioTextRegion => ({
  id: "r1",
  bbox: [0, 0, 200, 80],
  score: 1,
  source: "model",
  modelKey: "detector",
  ...overrides,
});

describe("Persian RTL layout", () => {
  it("treats fa-IR as Persian and keeps Arabic as RTL without the Persian font", () => {
    expect(isPersianLanguage("fa-IR")).toBe(true);
    expect(isPersianLanguage("fa")).toBe(true);
    expect(isPersianLanguage("ar")).toBe(false);
    expect(usesRtlLayout("hello", "fa")).toBe(true);
    expect(usesRtlLayout("こんにちは", "ja")).toBe(false);
    expect(usesRtlLayout(`می${ZWNJ}خواهم`, "en")).toBe(true);
  });

  it("does not hyphenate inside a ZWNJ word", () => {
    const word = `می${ZWNJ}خواهم`;
    expect(isUnbreakableRtlToken(word)).toBe(true);
    expect(getWordBreakOffsets(word, "fa")).toEqual([]);
    expect(word.split(" ").length).toBe(1);

    const wrapped = wrapParagraphGreedy(
      measure,
      `${word} کتاب`,
      segmentText(word).length,
      true,
      "fa",
    );
    expect(wrapped[0]).toBe(word);
    expect(wrapped.join("")).toContain(ZWNJ);
  });

  it("right-aligns a left edge and centres Persian dialogue in Vazirmatn", () => {
    expect(rtlAlignment("left")).toBe("right");
    expect(rtlAlignment("center")).toBe("center");

    const styled = applyRenderDefaultsToRegion(
      region({ detectedRenderMode: "text_bubble", renderStyle: { ...DEFAULT_RENDER_STYLE, textOrientation: "vertical", alignment: "left" } }),
      DEFAULT_RENDER_STYLE,
      (_region, style) => style,
      null,
      "fa-IR",
    );
    expect(styled.renderStyle?.fontFamily).toBe("Vazirmatn");
    expect(styled.renderStyle?.textOrientation).toBe("horizontal");
    expect(styled.renderStyle?.textPathMode).toBe("normal");
    expect(styled.renderStyle?.alignment).toBe("right");
    expect(styled.renderStyle?.hyphenationLanguage).toBe("fa-ir");

    const sfx = applyRenderDefaultsToRegion(
      region({ renderMode: "text_sfx" }),
      DEFAULT_RENDER_STYLE,
      (_region, style) => style,
      null,
      "fa",
    );
    expect(sfx.renderStyle?.fontFamily).toBe("Lalezar");
  });
});
