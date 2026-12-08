/**
 * Ingress-marker header hygiene (D32-A1, architecture §2.7.1). Header hygiene only — never authorization (D19).
 *
 * - Always delete the marker, `X-Real-IP` and `Forwarded`.
 * - Keep `X-Forwarded-For` only when the request carries a marker equal to a configured token
 *   (constant-time comparison of SHA-256 digests); otherwise delete it.
 * - Tokens shorter than 32 bytes are ignored, so a missing or short configuration never matches (fail closed).
 * - Rotation: the current and the previous token are both accepted while the previous one is configured.
 * The marker value is never logged or returned.
 */
import { createHash, timingSafeEqual } from "node:crypto";

export const MARKER_HEADER = "x-eeip-ingress-token";
export const MIN_TOKEN_BYTES = 32;
const ALWAYS_REMOVED = [MARKER_HEADER, "x-real-ip", "forwarded"] as const;

export interface IngressTokenEnv {
  EEIP_INGRESS_TOKEN?: string;
  EEIP_INGRESS_TOKEN_PREVIOUS?: string;
}

const digest = (value: string): Buffer => createHash("sha256").update(value, "utf8").digest();

/** SHA-256 digests of the configured tokens that are long enough to be accepted. */
export function configuredTokenDigests(env: IngressTokenEnv): Buffer[] {
  return [env.EEIP_INGRESS_TOKEN, env.EEIP_INGRESS_TOKEN_PREVIOUS]
    .filter((t): t is string => typeof t === "string" && Buffer.byteLength(t, "utf8") >= MIN_TOKEN_BYTES)
    .map(digest);
}

export function markerMatches(presented: string | null, tokenDigests: readonly Buffer[]): boolean {
  if (presented === null || tokenDigests.length === 0) return false;
  const presentedDigest = digest(presented);
  let matched = false;
  for (const tokenDigest of tokenDigests) {
    // Evaluate every configured token so timing does not reveal which one matched.
    matched = timingSafeEqual(presentedDigest, tokenDigest) || matched;
  }
  return matched;
}

export function sanitizeForwardingHeaders(input: Headers, tokenDigests: readonly Buffer[]): Headers {
  const headers = new Headers(input);
  const trusted = markerMatches(headers.get(MARKER_HEADER), tokenDigests);
  for (const name of ALWAYS_REMOVED) headers.delete(name);
  if (!trusted) headers.delete("x-forwarded-for");
  return headers;
}
