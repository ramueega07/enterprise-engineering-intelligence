// Next.js 16 request proxy (formerly middleware): forwarding-header hygiene for D32-A1. Not authorization (D19).
import { NextResponse, type NextRequest } from "next/server";
import { configuredTokenDigests, sanitizeForwardingHeaders } from "@/lib/ingress-marker";

// Read once at start-up; rotating the token means recreating the container (README: "Ingress marker rotation").
const tokenDigests = configuredTokenDigests({
  EEIP_INGRESS_TOKEN: process.env.EEIP_INGRESS_TOKEN,
  EEIP_INGRESS_TOKEN_PREVIOUS: process.env.EEIP_INGRESS_TOKEN_PREVIOUS,
});

export function proxy(request: NextRequest) {
  return NextResponse.next({ request: { headers: sanitizeForwardingHeaders(request.headers, tokenDigests) } });
}
