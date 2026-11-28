import { DEFAULT_RENDER_STYLE } from "../constants/dashboard.constants";
import type { RenderTextStyle } from "./renderStyle";
import type {
  TypographyPresetStateV1,
  TypographyStylePreset,
} from "./types";
import { LALEZAR_FAMILY, VAZIRMATN_FAMILY } from "../utils/rtlText";

export const PERSIAN_DIALOGUE_PRESET_ID = "typo-preset-persian-dialogue";
export const PERSIAN_DISPLAY_PRESET_ID = "typo-preset-persian-display";

const SEED_TIMESTAMP = 1;

const dialogueStyle = (): RenderTextStyle => ({
  ...DEFAULT_RENDER_STYLE,
  fontFamily: VAZIRMATN_FAMILY,
  alignment: "center",
  textOrientation: "horizontal",
  textPathMode: "normal",
  uppercase: false,
  hyphenationEnabled: false,
  hyphenationLanguage: "fa",
});

const displayStyle = (): RenderTextStyle => ({
  ...dialogueStyle(),
  fontFamily: LALEZAR_FAMILY,
  fontSize: 200,
  outlineWidth: 4,
});

const PERSIAN_SEED_PRESETS: readonly TypographyStylePreset[] = [
  {
    id: PERSIAN_DIALOGUE_PRESET_ID,
    folderId: null,
    name: "Persian · Dialogue",
    description: "Vazirmatn, centred, for Farsi speech bubbles. Keeps ZWNJ half-spaces.",
    style: dialogueStyle(),
    defaultShapeKind: "rounded",
    padding: 12,
    createdAt: SEED_TIMESTAMP,
    updatedAt: SEED_TIMESTAMP,
  },
  {
    id: PERSIAN_DISPLAY_PRESET_ID,
    folderId: null,
    name: "Persian · Titles & SFX",
    description: "Lalezar, centred, for Persian titles and sound effects.",
    style: displayStyle(),
    defaultShapeKind: "square",
    padding: 8,
    createdAt: SEED_TIMESTAMP,
    updatedAt: SEED_TIMESTAMP,
  },
];

export const seedPersianTypographyPresets = (
  state: TypographyPresetStateV1,
): TypographyPresetStateV1 => {
  if (!state || typeof state !== "object" || !Array.isArray(state.presets)) return state;
  const present = new Set(state.presets.map((preset) => preset.id));
  const missing = PERSIAN_SEED_PRESETS.filter((preset) => !present.has(preset.id));
  if (missing.length === 0) return state;
  return { ...state, presets: [...state.presets, ...missing] };
};
