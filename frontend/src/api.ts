import type { Invitation } from "./types";
const API_URL = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api"
).replace(/\/$/, "");

export async function getInvitation(token: string): Promise<Invitation> {
  const response = await fetch(`${API_URL}/invitations/${token}/`);
  const data = await response.json();
  if (!response.ok)
    throw new Error(data.detail || "Could not load this invitation.");
  return data as Invitation;
}

export async function createPoster(
  token: string,
  values: { name: string; template: string; photo: File },
): Promise<{ message: string; poster_url: string }> {
  const body = new FormData();
  body.append("name", values.name);
  body.append("template", values.template);
  body.append("photo", values.photo);

  const response = await fetch(`${API_URL}/invitations/${token}/generate/`, {
    method: "POST",
    body,
  });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "Poster generation failed.");
  return data;
}
