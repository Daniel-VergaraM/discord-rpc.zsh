
# Discord RPC Plugin for Oh My Zsh

This plugin displays your terminal activity as a Discord Rich Presence.

## Prerequisites

This plugin requires the `pypresence` library to be installed. You can install it using pip:

```sh
pip install pypresence
```

## Installation

1.  **Clone this repository into your Oh My Zsh custom plugins directory:**

    ```sh
    git clone https://github.com/Daniel-VergaraM/discord-rpc.zsh ${ZSH_CUSTOM:-~/.oh-my-zsh/custom}/plugins/discord-rpc
    ```

2.  **Add `discord-rpc` to the `plugins` array in your `~/.zshrc` file:**

    ```sh
    plugins=(... discord-rpc)
    ```

3.  **Reload your shell:**

    ```sh
    source ~/.zshrc # or omz reload (if using oh-my-zsh)
    ```

## Configuration

1.  **Create a new Discord Application:**

    *   Go to the [Discord Developer Portal](https://discord.com/developers/applications).
    *   Click on "New Application".
    *   Give it a name (e.g., "Terminal").
    *   Go to the "Rich Presence" tab and upload your assets (images).

2.  **Set the `DISCORD_CLIENT_ID` environment variable:**

    *   In your `~/.zshrc` file, add the following line:

        ```sh
        export DISCORD_CLIENT_ID="<your_client_id>"
        ```

    *   You can find your Client ID on the "General Information" page of your Discord Application.

3.  **(Optional) Customize the presence information:**

    You can customize the presence information by setting the following environment variables in your `~/.zshrc` file:

    *   `DISCORD_STATE`: The state of the presence (default: "In a shell").
    *   `DISCORD_DETAILS`: The details of the presence (default: "Working on a project").
    *   `DISCORD_LARGE_IMAGE`: The key of the large image to display (default: "terminal").
    *   `DISCORD_LARGE_TEXT`: The text to display when hovering over the large image (default: "Terminal").
    *   `DISCORD_SMALL_IMAGE`: The key of the small image to display (default: "oh-my-zsh").
    *   `DISCORD_SMALL_TEXT`: The text to display when hovering over the small image (default: "Oh My Zsh").
