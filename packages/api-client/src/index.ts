// API-client foundation. `schema.d.ts` is generated from the FastAPI OpenAPI document (`pnpm generate`);
// never edit it by hand. Feature code (M2+) builds typed calls on `apiFetch` and the generated `paths` types.
export type { components, paths } from "./schema";

/** RFC 9457 problem details, as returned by every FastAPI error response. */
export interface ProblemDetails {
  type: string;
  title: string;
  status: number;
  detail?: string;
  correlation_id?: string;
  [key: string]: unknown;
}

export class ApiError extends Error {
  constructor(
    readonly status: number,
    readonly problem: ProblemDetails | null,
    readonly correlationId: string | null,
  ) {
    super(problem?.detail ?? problem?.title ?? `HTTP ${status}`);
    this.name = "ApiError";
  }
}

/** Same-origin call to `/api/...` through the ingress; cookies are sent, errors become `ApiError`. */
export async function apiFetch<T>(path: `/api/${string}`, init: RequestInit = {}): Promise<T> {
  const response = await fetch(path, { credentials: "same-origin", ...init });
  const correlationId = response.headers.get("x-correlation-id");
  if (!response.ok) {
    const isProblem = response.headers.get("content-type")?.startsWith("application/problem+json") ?? false;
    throw new ApiError(response.status, isProblem ? ((await response.json()) as ProblemDetails) : null, correlationId);
  }
  return (await response.json()) as T;
}
