// Vercel Node.js Serverless Function: mints a LiveKit access token for Sol reception agent calls.
// Accepts POST requests from TokenSource.endpoint('/api/token').

import type { VercelRequest, VercelResponse } from "@vercel/node";
import { randomBytes } from "node:crypto";
import { AccessToken, RoomConfiguration } from "livekit-server-sdk";

const ORIGIN_ALLOWLIST = [
  /^https:\/\/solreception\.com$/,
  /^https:\/\/www\.solreception\.com$/,
  /^https:\/\/([a-z0-9-]+\.)?solreception\.tech$/,
  /^https:\/\/[a-z0-9-]*sol-reception[a-z0-9-]*\.vercel\.app$/,
  // Client sites with a live Sol widget.
  // Studio Borja (Tijuana): add his own domain here when he has one.
  /^https:\/\/studio-borja\.vercel\.app$/,
  // LNL AI Agency's own site: "Talk to our AI" reaches the lnl_agency_sales persona.
  /^https:\/\/(www\.)?lnlaiagency\.com$/,
  /^https:\/\/cyberpunk-ai-agency[a-z0-9-]*\.vercel\.app$/, // its Vercel project is "cyberpunk-ai-agency"
  /^http:\/\/localhost(:\d+)?$/,
];

function setCorsHeaders(req: VercelRequest, res: VercelResponse) {
  const origin = req.headers.origin as string | undefined;
  const allowed = origin && ORIGIN_ALLOWLIST.some((re) => re.test(origin)) ? origin : "";
  res.setHeader("Access-Control-Allow-Origin", allowed);
  res.setHeader("Access-Control-Allow-Methods", "POST, OPTIONS");
  res.setHeader("Access-Control-Allow-Headers", "Content-Type");
  res.setHeader("Access-Control-Max-Age", "600");
  res.setHeader("Vary", "Origin");
}

// Only the persona choice comes from the browser. Room name, identity, metadata
// and room config are always set here, so a visitor can never pick (or join)
// another caller's room or redirect the agent dispatch.
interface TokenRequestBody {
  participant_name?: string;
  participant_attributes?: Record<string, unknown>;
}

// Caller attributes the agent reads. Anything else a client sends is dropped.
const ALLOWED_ATTRIBUTES = ["vertical"] as const;

function cleanAttributes(raw: unknown): Record<string, string> {
  const out: Record<string, string> = {};
  if (!raw || typeof raw !== "object") return out;
  for (const key of ALLOWED_ATTRIBUTES) {
    const v = (raw as Record<string, unknown>)[key];
    if (typeof v === "string" && /^[a-z0-9_-]{1,40}$/i.test(v.trim())) out[key] = v.trim();
  }
  return out;
}

export default async function handler(req: VercelRequest, res: VercelResponse) {
  setCorsHeaders(req, res);

  if (req.method === "OPTIONS") {
    return res.status(204).end();
  }

  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed" });
  }

  const apiKey = process.env.LIVEKIT_API_KEY || process.env.SOL_RECEPTION_LIVEKIT_API_KEY;
  const apiSecret = process.env.LIVEKIT_API_SECRET || process.env.SOL_RECEPTION_LIVEKIT_API_SECRET;
  const serverUrl =
    process.env.LIVEKIT_URL ||
    process.env.SOL_RECEPTION_LIVEKIT_URL ||
    "wss://sol-reception-jf7xerwe.livekit.cloud";

  if (!apiKey || !apiSecret || !serverUrl) {
    const missing: string[] = [];
    if (!apiKey) missing.push("LIVEKIT_API_KEY");
    if (!apiSecret) missing.push("LIVEKIT_API_SECRET");
    if (!serverUrl) missing.push("LIVEKIT_URL");
    return res.status(503).json({ error: "LiveKit is not configured", missing });
  }

  let body: TokenRequestBody = {};
  try {
    body = typeof req.body === "string" ? JSON.parse(req.body || "{}") : (req.body || {});
  } catch {
    return res.status(400).json({ error: "Invalid JSON body" });
  }
  if (!body || typeof body !== "object" || Array.isArray(body)) body = {};
  // Unguessable, server-chosen room and identity for every call.
  const id = randomBytes(12).toString("hex");
  const roomName = `sol-reception-${id}`;
  const identity = `web-${id}`;
  const displayName =
    typeof body.participant_name === "string" && body.participant_name.trim()
      ? body.participant_name.trim().slice(0, 60)
      : "Web visitor";

  const at = new AccessToken(apiKey, apiSecret, {
    identity,
    name: displayName,
    attributes: cleanAttributes(body.participant_attributes),
    ttl: "15m",
  });
  at.addGrant({
    roomJoin: true,
    room: roomName,
    canPublish: true,
    canSubscribe: true,
  });
  at.roomConfig = RoomConfiguration.fromJson({
    agents: [{ agent_name: "sol-reception" }],
    emptyTimeout: 60,
    departureTimeout: 30,
  });

  const participantToken = await at.toJwt();

  return res.status(201).json({
    server_url: serverUrl,
    participant_token: participantToken,
  });
}
