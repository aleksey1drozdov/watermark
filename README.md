# _> WATERMARK_OVERLAY
| AI generated | Windows |

A simple and lightweight tool for overlaying a semi-transparent watermark on top of all windows across all your monitors.

### Key Features

*   **Always on Top**: The overlay is displayed on top of all running applications.
*   **Transparent for Clicks**: The program doesn't interfere with your work — all mouse clicks pass through the text directly into active windows.
*   **Multi-Monitor Support**: The watermark is automatically duplicated on all connected screens.
*   **Flexible Configuration**: Change settings at any time via the system tray menu:
    *   Text (multi-line input supported).
    *   Overall overlay opacity.
    *   Font size.
*   **Background Customization**: If a `sprite.png` file is placed in the program folder, it will be used as a repeating background pattern under the text.
*   **On/Off Mode**: Quickly hide and show the overlay via the menu.
*   **Settings Persistence**: All changes are saved to a configuration file and applied automatically on the next launch.

### How to Use

1. Run `WATERMARK_OVERLAY.exe`.
2. Find the application icon in the system tray (near the clock).
3. Left-click or right-click the icon to open the settings menu.
4. Use the corresponding menu items to customize the appearance.

### Building from Source

If you want to build the program yourself:
1. Install Python (version 3.10+ recommended).
2. Run the `build.bat` file.
3. The script will automatically install necessary dependencies (`PyQt6`, `PyInstaller`) and create an executable file in the `dist` folder.

### Built With

This project was created using the following tools:

*   **PyCharm**: The IDE used for development.
*   **Junie (Gemini)**: The AI assistant that helped with coding, architecture, and documentation.
