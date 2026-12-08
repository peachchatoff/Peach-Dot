type Workspace = "personal" | "peach_corp";

type WorkerEnv = Env & {
	PEACH_DOT_API_TOKEN?: string;
};

type ConversationRow = {
	id: string;
	title: string;
	workspace: Workspace;
	created_at: string;
	updated_at: string;
};

type MessageRow = {
	id: string;
	conversation_id: string;
	role: "user" | "assistant";
	content: string;
	created_at: string;
};

type MemoryRow = {
	id: string;
	workspace: Workspace;
	content: string;
	category: string | null;
	created_at: string;
	updated_at: string;
};

function json(data: unknown, status = 200): Response {
	return Response.json(data, {
		status,
		headers: { "Cache-Control": "no-store" },
	});
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === "object" && value !== null && !Array.isArray(value);
}

function isWorkspace(value: unknown): value is Workspace {
	return value === "personal" || value === "peach_corp";
}

async function readJson(request: Request): Promise<Record<string, unknown> | null> {
	try {
		const value: unknown = await request.json();
		return isRecord(value) ? value : null;
	} catch {
		return null;
	}
}

function authorized(request: Request, env: WorkerEnv): boolean {
	const expectedToken = env.PEACH_DOT_API_TOKEN;
	return Boolean(
		expectedToken &&
		request.headers.get("Authorization") === `Bearer ${expectedToken}`,
	);
}

async function conversationExists(
	db: D1Database,
	id: string,
	workspace: Workspace,
): Promise<boolean> {
	const row = await db
		.prepare("SELECT id FROM conversations WHERE id = ? AND workspace = ?")
		.bind(id, workspace)
		.first<{ id: string }>();
	return row !== null;
}

export default {
	async fetch(request: Request, env: WorkerEnv): Promise<Response> {
		const url = new URL(request.url);
		const method = request.method;

		if (url.pathname === "/health") {
			if (method !== "GET") return json({ error: "Method not allowed" }, 405);
			return json({ status: "ok", service: "peach-dot-worker" });
		}

		if (url.pathname === "/db-check") {
			if (method !== "GET") return json({ error: "Method not allowed" }, 405);
			if (!env.PEACH_DOT_API_TOKEN) {
				return json({ error: "Service authentication is not configured" }, 503);
			}
			if (!authorized(request, env)) return json({ error: "Unauthorized" }, 401);

			try {
				await env.DB.prepare("SELECT 1 AS connected").first();
				return json({ status: "ok", database: "connected" });
			} catch {
				return json({ error: "Database connection failed" }, 502);
			}
		}

		if (!env.PEACH_DOT_API_TOKEN) {
			return json({ error: "Service authentication is not configured" }, 503);
		}
		if (!authorized(request, env)) return json({ error: "Unauthorized" }, 401);

		const parts = url.pathname.split("/").filter(Boolean);

		// GET /api/v1/conversations?workspace=personal
		// POST /api/v1/conversations
		if (url.pathname === "/api/v1/conversations") {
			if (method === "GET") {
				const workspace = url.searchParams.get("workspace");
				if (!isWorkspace(workspace)) {
					return json({ error: "A valid workspace is required" }, 400);
				}

				try {
					const result = await env.DB.prepare(
						"SELECT id, title, workspace, created_at, updated_at FROM conversations WHERE workspace = ? ORDER BY updated_at DESC LIMIT 100",
					)
						.bind(workspace)
						.all<ConversationRow>();
					return json({ conversations: result.results });
				} catch {
					return json({ error: "Could not load conversations" }, 502);
				}
			}

			if (method === "POST") {
				const body = await readJson(request);
				if (!body || !isWorkspace(body.workspace)) {
					return json({ error: "A valid workspace is required" }, 400);
				}

				const title =
					typeof body.title === "string" && body.title.trim()
						? body.title.trim()
						: "Nouvelle conversation";
				if (title.length > 120) {
					return json({ error: "Title must be 120 characters or fewer" }, 400);
				}

				const id = crypto.randomUUID();
				try {
					await env.DB.prepare(
						"INSERT INTO conversations (id, title, workspace) VALUES (?, ?, ?)",
					)
						.bind(id, title, body.workspace)
						.run();
					const conversation = await env.DB.prepare(
						"SELECT id, title, workspace, created_at, updated_at FROM conversations WHERE id = ?",
					)
						.bind(id)
						.first<ConversationRow>();
					return json({ conversation }, 201);
				} catch {
					return json({ error: "Could not create conversation" }, 502);
				}
			}

			return json({ error: "Method not allowed" }, 405);
		}

		// GET /api/v1/conversations/:id/messages
		// POST /api/v1/conversations/:id/messages
		if (
			parts.length === 5 &&
			parts[0] === "api" &&
			parts[1] === "v1" &&
			parts[2] === "conversations" &&
			parts[4] === "messages"
		) {
			const conversationId = parts[3];
			const workspace = url.searchParams.get("workspace");
			if (!isWorkspace(workspace)) {
				return json({ error: "A valid workspace is required" }, 400);
			}

			try {
				if (!(await conversationExists(env.DB, conversationId, workspace))) {
					return json({ error: "Conversation not found" }, 404);
				}

				if (method === "GET") {
					const result = await env.DB.prepare(
						"SELECT id, conversation_id, role, content, created_at FROM messages WHERE conversation_id = ? ORDER BY created_at ASC LIMIT 500",
					)
						.bind(conversationId)
						.all<MessageRow>();
					return json({ messages: result.results });
				}

				if (method === "POST") {
					const body = await readJson(request);
					if (
						!body ||
						(body.role !== "user" && body.role !== "assistant") ||
						typeof body.content !== "string" ||
						!body.content.trim()
					) {
						return json({ error: "A valid role and non-empty content are required" }, 400);
					}
					if (body.content.length > 8000) {
						return json({ error: "Message must be 8000 characters or fewer" }, 400);
					}

					const id = crypto.randomUUID();
					await env.DB.batch([
						env.DB.prepare(
							"INSERT INTO messages (id, conversation_id, role, content) VALUES (?, ?, ?, ?)",
						).bind(id, conversationId, body.role, body.content.trim()),
						env.DB.prepare(
							"UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
						).bind(conversationId),
					]);
					const message = await env.DB.prepare(
						"SELECT id, conversation_id, role, content, created_at FROM messages WHERE id = ?",
					)
						.bind(id)
						.first<MessageRow>();
					return json({ message }, 201);
				}

				return json({ error: "Method not allowed" }, 405);
			} catch {
				return json({ error: "Could not access conversation messages" }, 502);
			}
		}

		// PATCH /api/v1/conversations/:id
		// DELETE /api/v1/conversations/:id
		if (
			parts.length === 4 &&
			parts[0] === "api" &&
			parts[1] === "v1" &&
			parts[2] === "conversations"
		) {
			const conversationId = parts[3];
			const body = method === "PATCH" || method === "DELETE" ? await readJson(request) : null;
			const workspaceValue =
				body?.workspace ?? url.searchParams.get("workspace");
			if (!isWorkspace(workspaceValue)) {
				return json({ error: "A valid workspace is required" }, 400);
			}
			const workspace = workspaceValue;

			try {
				if (!(await conversationExists(env.DB, conversationId, workspace))) {
					return json({ error: "Conversation not found" }, 404);
				}

				if (method === "PATCH") {
					if (!body || typeof body.title !== "string" || !body.title.trim()) {
						return json({ error: "A non-empty title is required" }, 400);
					}
					const title = body.title.trim();
					if (title.length > 120) {
						return json({ error: "Title must be 120 characters or fewer" }, 400);
					}

					await env.DB.prepare(
						"UPDATE conversations SET title = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND workspace = ?",
					)
						.bind(title, conversationId, workspace)
						.run();
					const conversation = await env.DB.prepare(
						"SELECT id, title, workspace, created_at, updated_at FROM conversations WHERE id = ?",
					)
						.bind(conversationId)
						.first<ConversationRow>();
					return json({ conversation });
				}

				if (method === "DELETE") {
					await env.DB.batch([
						env.DB.prepare("DELETE FROM messages WHERE conversation_id = ?").bind(conversationId),
						env.DB.prepare(
							"DELETE FROM conversations WHERE id = ? AND workspace = ?",
						).bind(conversationId, workspace),
					]);
					return json({ status: "deleted", id: conversationId });
				}

				if (method === "GET") {
					const conversation = await env.DB.prepare(
						"SELECT id, title, workspace, created_at, updated_at FROM conversations WHERE id = ? AND workspace = ?",
					)
						.bind(conversationId, workspace)
						.first<ConversationRow>();
					return json({ conversation });
				}

				return json({ error: "Method not allowed" }, 405);
			} catch {
				return json({ error: "Could not update conversation" }, 502);
			}
		}

		// GET /api/v1/memories?workspace=personal
		// POST /api/v1/memories
		if (url.pathname === "/api/v1/memories") {
			if (method === "GET") {
				const workspace = url.searchParams.get("workspace");
				if (!isWorkspace(workspace)) {
					return json({ error: "A valid workspace is required" }, 400);
				}
				try {
					const result = await env.DB.prepare(
						"SELECT id, workspace, content, category, created_at, updated_at FROM memories WHERE workspace = ? ORDER BY updated_at DESC LIMIT 200",
					)
						.bind(workspace)
						.all<MemoryRow>();
					return json({ memories: result.results });
				} catch {
					return json({ error: "Could not load memories" }, 502);
				}
			}

			if (method === "POST") {
				const body = await readJson(request);
				if (
					!body ||
					!isWorkspace(body.workspace) ||
					typeof body.content !== "string" ||
					!body.content.trim()
				) {
					return json({ error: "A valid workspace and non-empty content are required" }, 400);
				}
				if (body.content.length > 4000) {
					return json({ error: "Memory must be 4000 characters or fewer" }, 400);
				}
				const category =
					typeof body.category === "string" && body.category.trim()
						? body.category.trim()
						: null;
				if (category && category.length > 80) {
					return json({ error: "Category must be 80 characters or fewer" }, 400);
				}

				try {
					const id = crypto.randomUUID();
					await env.DB.prepare(
						"INSERT INTO memories (id, workspace, content, category) VALUES (?, ?, ?, ?)",
					)
						.bind(id, body.workspace, body.content.trim(), category)
						.run();
					const memory = await env.DB.prepare(
						"SELECT id, workspace, content, category, created_at, updated_at FROM memories WHERE id = ?",
					)
						.bind(id)
						.first<MemoryRow>();
					return json({ memory }, 201);
				} catch {
					return json({ error: "Could not create memory" }, 502);
				}
			}

			return json({ error: "Method not allowed" }, 405);
		}

		// DELETE /api/v1/memories/:id?workspace=personal
		if (
			parts.length === 4 &&
			parts[0] === "api" &&
			parts[1] === "v1" &&
			parts[2] === "memories"
		) {
			if (method !== "DELETE") return json({ error: "Method not allowed" }, 405);
			const workspace = url.searchParams.get("workspace");
			if (!isWorkspace(workspace)) {
				return json({ error: "A valid workspace is required" }, 400);
			}
			try {
				const result = await env.DB.prepare(
					"DELETE FROM memories WHERE id = ? AND workspace = ?",
				)
					.bind(parts[3], workspace)
					.run();
				if (!result.meta.changes) return json({ error: "Memory not found" }, 404);
				return json({ status: "deleted", id: parts[3] });
			} catch {
				return json({ error: "Could not delete memory" }, 502);
			}
		}

		return json({ error: "Not found" }, 404);
	},
} satisfies ExportedHandler<WorkerEnv>;
