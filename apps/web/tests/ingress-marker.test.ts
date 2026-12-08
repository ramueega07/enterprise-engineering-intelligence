import { describe, expect, it } from "vitest";
import { configuredTokenDigests, markerMatches, MARKER_HEADER, sanitizeForwardingHeaders } from "../src/lib/ingress-marker";

const CURRENT = "c".repeat(43);
const PREVIOUS = "p".repeat(43);
const spoofed = (marker?: string) => {
  const h = new Headers({
    "x-forwarded-for": "203.0.113.9",
    "x-real-ip": "203.0.113.9",
    forwarded: "for=203.0.113.9",
    cookie: "session=abc",
    "x-csrf-token": "csrf-1",
  });
  if (marker !== undefined) h.set(MARKER_HEADER, marker);
  return h;
};

describe("sanitizeForwardingHeaders", () => {
  const digests = configuredTokenDigests({ EEIP_INGRESS_TOKEN: CURRENT });

  it("keeps X-Forwarded-For only with the configured marker, and always strips the rest", () => {
    const out = sanitizeForwardingHeaders(spoofed(CURRENT), digests);
    expect(out.get("x-forwarded-for")).toBe("203.0.113.9");
    expect(out.has(MARKER_HEADER)).toBe(false);
    expect(out.has("x-real-ip")).toBe(false);
    expect(out.has("forwarded")).toBe(false);
    expect(out.get("cookie")).toBe("session=abc");
    expect(out.get("x-csrf-token")).toBe("csrf-1");
  });

  it.each([
    ["no marker", undefined],
    ["empty marker", ""],
    ["wrong marker of the correct length", "x".repeat(43)],
    ["marker with a suffix", `${CURRENT}x`],
  ])("drops forwarding headers with %s (IP-3, IP-6)", (_label, marker) => {
    const out = sanitizeForwardingHeaders(spoofed(marker), digests);
    expect(out.has("x-forwarded-for")).toBe(false);
    expect(out.has(MARKER_HEADER)).toBe(false);
  });

  it("drops forwarding headers when the marker header is repeated", () => {
    const h = spoofed(CURRENT);
    h.append(MARKER_HEADER, CURRENT);
    expect(sanitizeForwardingHeaders(h, digests).has("x-forwarded-for")).toBe(false);
  });
});

describe("fail closed (IP-9)", () => {
  it.each([
    ["missing", {}],
    ["empty", { EEIP_INGRESS_TOKEN: "" }],
    ["16 bytes", { EEIP_INGRESS_TOKEN: "s".repeat(16) }],
    ["31 bytes", { EEIP_INGRESS_TOKEN: "s".repeat(31) }],
  ])("a %s configured token never matches", (_label, env) => {
    const digests = configuredTokenDigests(env);
    expect(digests).toHaveLength(0);
    const token = (env as { EEIP_INGRESS_TOKEN?: string }).EEIP_INGRESS_TOKEN ?? "";
    expect(sanitizeForwardingHeaders(spoofed(token), digests).has("x-forwarded-for")).toBe(false);
  });
});

describe("rotation (IP-10)", () => {
  it("accepts current and previous during the window, then only current", () => {
    const during = configuredTokenDigests({ EEIP_INGRESS_TOKEN: CURRENT, EEIP_INGRESS_TOKEN_PREVIOUS: PREVIOUS });
    expect(markerMatches(CURRENT, during)).toBe(true);
    expect(markerMatches(PREVIOUS, during)).toBe(true);
    const after = configuredTokenDigests({ EEIP_INGRESS_TOKEN: CURRENT });
    expect(markerMatches(CURRENT, after)).toBe(true);
    expect(markerMatches(PREVIOUS, after)).toBe(false);
  });
});
