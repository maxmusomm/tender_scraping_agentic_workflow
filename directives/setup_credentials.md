# Setup Guide: Credentials & Environment Variables

This guide explains how to obtain the necessary credentials and values for the `execution/.env` file.

## 1. Google Cloud Project Setup

To write to Google Sheets, you need a Google Cloud Project with the Sheets API enabled.

1.  **Go to the Google Cloud Console**: [https://console.cloud.google.com/](https://console.cloud.google.com/)
2.  **Create a New Project**:
    *   Click the project dropdown in the top bar.
    *   Click **"New Project"**.
    *   Name it (e.g., "Tender Scraper") and click **"Create"**.
3.  **Enable APIs**:
    *   Go to **"APIs & Services" > "Library"** in the sidebar.
    *   Search for **"Google Sheets API"** and click **"Enable"**.
    *   Search for **"Google Drive API"** and click **"Enable"**.

## 2. OAuth Credentials (`GOOGLE_OAUTH_CLIENT_FILE`)

The scraper uses OAuth 2.0 to access your Google Sheets as you.

1.  **Configure OAuth Consent Screen**:
    *   Go to **"APIs & Services" > "OAuth consent screen"**.
    *   Choose **"External"** (or Internal if you have a Workspace). Click **"Create"**.
    *   **App Information**: Fill in "App name" (e.g., Tender Scraper) and "User support email".
    *   **Developer Contact Information**: Fill in your email.
    *   Click **"Save and Continue"** through the scopes and test users sections (since you are testing, you can add your own email as a Test User to be safe, though often not strictly required for "External" in testing mode, it's good practice).
    *   **Important**: Make sure to add your Google email address under **"Test users"**.
2.  **Create Credentials**:
    *   Go to **"APIs & Services" > "Credentials"**.
    *   Click **"+ CREATE CREDENTIALS"** > **"OAuth client ID"**.
    *   **Application type**: Select **"Desktop app"**.
    *   **Name**: "Scraper Desktop Client" (or similar).
    *   Click **"Create"**.
3.  **Download JSON**:
    *   After creation, a popup will appear. Click the **"Download JSON"** button (or find the download icon next to your new client ID in the list).
    *   Save this file as `credentials.json` in your `execution/` directory (or wherever `GOOGLE_OAUTH_CLIENT_FILE` points to).

## 3. Google Sheet ID (`GSHEET_ID`)

1.  **Create a Sheet**: Go to [sheets.google.com](https://docs.google.com/spreadsheets) and create a new blank spreadsheet.
2.  **Name the Sheet**: Give it a name like "Tender Data".
3.  **Get the ID**:
    *   Look at the URL in your browser. It looks like this:
        `https://docs.google.com/spreadsheets/d/1aBcDeFgHiJkLmNoPqRsTuVwXyZ/edit#gid=0`
    *   The **ID** is the long string between `/d/` and `/edit`.
    *   In this example: `1aBcDeFgHiJkLmNoPqRsTuVwXyZ`.
    *   Paste this value into `GSHEET_ID` in your `.env` file.
4.  **Rename Worksheet** (Optional):
    *   By default, the tab is named "Sheet1".
    *   If you change `GSHEET_SHEET_NAME` in `.env` to "Tenders", make sure to rename the tab in the spreadsheet to "Tenders", or the script will try to create it directly.

## 4. Other Variables

*   **`SCRAPE_USER_AGENT`**:
    *   This is what websites see when your bot visits them.
    *   Good practice: Identify your bot and provide a way to contact you.
    *   Example: `MyTenderBot/1.0 (contact: myname@example.com)`
*   **`RATE_LIMIT_PER_MIN`**:
    *   Start valid low (e.g., 60) to be polite. Increase only if necessary and the target site permits.

## 5. LLM API Key (`GOOGLE_API_KEY`)

To allow the scaper to "read" the pages, you need a Gemini API Key.
1.  Go to [Google AI Studio](https://aistudio.google.com/).
2.  Click **"Get API key"**.
3.  Click **"Create API key in new project"**.
4.  Copy the key and add it to your `.env` file:
    ```bash
    GOOGLE_API_KEY="your_api_key_here"
    ```

---

## Authentication Flow

The first time you run the script with `--commit`:
1.  A browser window will open asking you to sign in to Google.
2.  You might see a "Google hasn't verified this app" warning (since you just created it). Click "Advanced" -> "Go to [App Name] (unsafe)" to proceed.
3.  Grant the requested permissions (View and manage Google Drive files / Spreadsheets).
4.  The script will save a `token.json` file. Subsequent runs will use this token automatically.
