import client from "./client";

export const getGmailStatus = () => client.get("/auth/gmail/status");

export const disconnectGmail = () => client.get("/auth/gmail/disconnect");

export const getGmailConnectUrl = () => client.get("/auth/gmail/connect");
