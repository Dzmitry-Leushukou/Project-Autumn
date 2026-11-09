// Синтетический профиль спроса (пики 08:30 и 18:00), mid — минуты от начала дня.
export function demandMultiplier(mid: number, profile: string) {
  const morning = Math.exp(-((mid - 510) ** 2) / (2 * 75 ** 2)),
    evening = Math.exp(-((mid - 1080) ** 2) / (2 * 90 ** 2));
  return profile === "flat"
    ? 1
    : profile === "morning"
      ? 0.25 + 0.9 * morning
      : 0.25 + 0.75 * morning + 0.9 * evening;
}
