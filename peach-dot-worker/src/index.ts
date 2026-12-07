type WorkerEnv = Env & {
	PEACH_DOT_API_TOKEN?: string;
};

function json(data: unknown, status = 200): Response {
	return Response.json(data, {
		status,
		headers: {
			"Cache-Control": "no-store",
		},
	});
}

export default {
	async fetch(request: Request, env: WorkerEnv): Promise<Response> {
		const url = new URL(request.url);

		if (url.pathname === "/health") {
			if (request.method !== "GET") {
				return json({ error: "Method not allowed" }, 405);
			}

			return json({ status: "ok", service: "peach-dot-worker" });
		}

		if (url.pathname === "/db-check") {
			if (request.method !== "GET") {
				return json({ error: "Method not allowed" }, 405);
			}

			const expectedToken = env.PEACH_DOT_API_TOKEN;
			if (!expectedToken) {
				return json({ error: "Service authentication is not configured" }, 503);
			}

			const authorization = request.headers.get("Authorization");
			if (authorization !== `Bearer ${expectedToken}`) {
				return json({ error: "Unauthorized" }, 401);
			}

			try {
				await env.DB.prepare("SELECT 1 AS connected").first();
				return json({ status: "ok", database: "connected" });
			} catch {
				return json({ error: "Database connection failed" }, 502);
			}
		}

		return json({ error: "Not found" }, 404);
	},
} satisfies ExportedHandler<WorkerEnv>;
