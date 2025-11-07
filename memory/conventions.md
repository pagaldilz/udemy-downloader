# Coding Conventions

## Overview
This document outlines the coding conventions and style guidelines used in the Udemy Downloader project.

## Python Style

### Code Formatting
- **Encoding**: Files use UTF-8 encoding with `# -*- coding: utf-8 -*-` header
- **Indentation**: 4 spaces (no tabs)
- **Line Length**: No strict limit enforced, but reasonable line length is maintained
- **Imports**: Standard library imports first, then third-party, then local imports
- **String Quotes**: Double quotes for strings (consistent throughout codebase)

### Naming Conventions
- **Functions**: `snake_case` (e.g., `extract_kid`, `process_lecture`, `handle_segments`)
- **Classes**: `PascalCase` (e.g., `Udemy`, `Session`, `UdemyAuth`, `SSLCiphers`)
- **Variables**: `snake_case` (e.g., `bearer_token`, `course_url`, `lecture_counter`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `CLIENT_SECRET`, `DOWNLOAD_DIR`, `LOG_LEVEL`)
- **Private Methods**: Prefix with single underscore `_` (e.g., `_get`, `_extract_course_info`, `_parse_lecture`)

### Global Variables
- Global variables are used extensively for configuration and state management
- Common globals include: `logger`, `bearer_token`, `course_url`, `quality`, `keys`, etc.
- Global state is initialized in `pre_run()` function

### Error Handling
- **Exception Handling**: Use try-except blocks with specific exception types when possible
- **Logging**: Use logger for errors, warnings, and info messages
- **Error Messages**: Descriptive error messages with context
- **Retry Logic**: Implemented for network requests (e.g., `_get` method retries up to 10 times)
- **Exit Codes**: Use `sys.exit(1)` for fatal errors

### Logging
- **Logger Setup**: Configured in `pre_run()` with both console and file handlers
- **Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Format**: `[%(asctime)s] [%(name)s] [%(funcName)s:%(lineno)d] %(levelname)s: %(message)s`
- **Colored Logs**: Console uses `ColoredFormatter`, file uses standard `Formatter`
- **Log Files**: Stored in `logs/` directory with timestamped filenames

### Function Documentation
- **Docstrings**: Used sparingly, mostly for complex functions
- **Comments**: Inline comments explain non-obvious logic
- **Author Attribution**: Some functions include `@author` comments (e.g., `@author Puyodead1`)

### Type Hints
- **Limited Usage**: Type hints are used minimally (e.g., `inputStr: str`, `pipe: IO[bytes]`)
- **Union Types**: Used for optional parameters (e.g., `Union[str | None]`)

## File Organization

### Module Structure
- **Main Entry Point**: `main.py` contains the primary execution logic
- **Constants**: All constants defined in `constants.py`
- **Utilities**: Helper functions in `utils.py`
- **Specialized Modules**: Separate files for specific functionality (e.g., `tls.py`, `vtt_to_srt.py`, `mp4parse.py`)

### Class Organization
- **Udemy Class**: Main class for Udemy API interactions
  - Methods prefixed with `_` are internal/private
  - Public methods handle course extraction and parsing
- **Session Class**: Handles HTTP session management
- **UdemyAuth Class**: Handles authentication (currently minimal implementation)

## Code Patterns

### Subprocess Execution
- Use `subprocess.Popen()` for external tool execution (ffmpeg, yt-dlp, aria2c)
- Log subprocess output using `log_subprocess_output()` helper
- Check return codes and handle errors appropriately

### File Path Handling
- Use `os.path.join()` for cross-platform path construction
- Use `Path` from `pathlib` in some newer code sections
- Sanitize filenames using `sanitize_filename()` from `pathvalidate`

### URL and API Handling
- API URLs defined in `URLS` class in `constants.py`
- Use `requests` library with custom `Session` class
- Custom SSL cipher configuration via `SSLCiphers` adapter

### Data Processing
- JSON handling for course data and configuration
- Pagination handled via `_handle_pagination()` method
- Course data cached to files when `--save-to-file` is used

## External Dependencies

### Required System Tools
- **ffmpeg**: Video processing and muxing
- **aria2c**: Download manager
- **shaka-packager**: DRM handling (though not actively used in current code)
- **yt-dlp**: Video downloader for HLS/DASH streams

### Python Packages
- Core: `requests`, `argparse`, `json`, `logging`, `subprocess`
- Media: `m3u8`, `yt-dlp`, `mpegdash`
- Utilities: `browser_cookie3`, `python-dotenv`, `pathvalidate`, `coloredlogs`, `tqdm`
- Parsing: `beautifulsoup4`, `lxml`, `protobuf`, `bitstring`
- Subtitles: `webvtt-py`, `pysrt`

## Command-Line Interface

### Argument Parsing
- Uses `argparse` module
- Long and short options provided (e.g., `-c`/`--course-url`)
- Boolean flags use `action="store_true"`
- Type validation for numeric arguments (e.g., `quality`, `concurrent_downloads`)

### Configuration Files
- **keyfile.json**: Contains DRM decryption keys (KID: Key mapping)
- **.env**: Optional bearer token storage (via `python-dotenv`)
- **cookies.txt**: Netscape format cookies file (optional)

## Platform Compatibility

### Windows Support
- Primary development platform
- Path handling uses Windows-compatible separators
- Command execution uses shell=True for subprocess calls

### Linux Support
- Uses `nice -n 7` for ffmpeg on non-Windows systems
- Path handling should work with forward slashes

### Cross-Platform Considerations
- Use `os.name == "nt"` to detect Windows
- File path operations use `os.path.join()` for compatibility

## Security Considerations

### Authentication
- Bearer tokens stored in environment variables or passed via CLI
- Cookies extracted from browsers using `browser_cookie3`
- SSL/TLS configuration via custom cipher list

### Sensitive Data
- Keys stored in `keyfile.json` (user-provided)
- Bearer tokens not logged in plain text
- Cookies handled securely via browser extraction

## Testing and Debugging

### Logging Levels
- **DEBUG**: Detailed execution information
- **INFO**: General progress and status
- **WARNING**: Non-fatal issues
- **ERROR**: Error conditions
- **CRITICAL**: Fatal errors

### Error Recovery
- Retry logic for network requests
- Graceful handling of missing files/tools
- Skip lectures/assets on errors (with logging)

## Code Quality

### Code Reuse
- Helper functions for common operations (e.g., `download_aria`, `process_caption`)
- Template-based HTML generation for quizzes and articles
- Reusable extraction methods in `Udemy` class

### Maintainability
- Clear separation of concerns (parsing, downloading, processing)
- Modular design with focused functions
- Consistent naming and structure

