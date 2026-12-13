import "server-only";

import { betterAuth } from "better-auth";
import { nextCookies } from "better-auth/next-js";

const allowedEmails = new Set(
    (process.env.ALLOWED_EMAILS ?? "")
    .split(",")
    .map((email) => email.trim().toLowerCase())
    .filter(Boolean),
);

export const auth = betterAuth({
  baseURL: process.env.BETTER_AUTH_URL,
  secret: process.env.BETTER_AUTH_SECRET,
  socialProviders: {
    google: {
      clientId: process.env.GOOGLE_CLIENT_ID as string,
      clientSecret: process.env.GOOGLE_CLIENT_SECRET as string,
      prompt: "select_account",
    },
  },
  user: {
    validateUserInfo: ({ user }) => {
      if (!allowedEmails.has((user.email ?? "").toLowerCase())) {
        return { error: "email_not_allowed" };
      }
    },
  },
  plugins: [nextCookies()],
});