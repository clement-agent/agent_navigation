import type { AskResponse } from "./types";

const API_URL = "/api/navigation/ask";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

/** Envoie la question au backend et renvoie la réponse unifiée. */
export async function ask(question: string): Promise<AskResponse> {
  let response: Response;
  try {
    response = await fetch(API_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
  } catch (err) {
    throw new ApiError(
      "Impossible de joindre le serveur. Vérifiez que l'API tourne.",
      0,
    );
  }

  let data: AskResponse & { detail?: string };
  try {
    data = await response.json();
  } catch {
    throw new ApiError("Réponse serveur illisible.", response.status);
  }

  if (!response.ok) {
    const detail =
      (data && data.detail) ||
      `Erreur ${response.status} lors du traitement de la demande.`;
    throw new ApiError(detail, response.status);
  }

  return data;
}
