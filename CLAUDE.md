# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A small personal learning project for experimenting with the Anthropic Python SDK (Claude Messages API). Scripts live in `code/`; there is no package structure, build system, test suite, or linter configured.

## Environment & commands

- Python 3.13 virtualenv at `chatbot-env/` (Windows layout: `chatbot-env/Scripts/`). Don't edit anything under it.
- Activate (PowerShell): `.\chatbot-env\Scripts\Activate.ps1` — or call the interpreter directly: `.\chatbot-env\Scripts\python.exe`
- Install deps: `.\chatbot-env\Scripts\python.exe -m pip install -r requirements.txt` (deps: `anthropic`, `python-dotenv`)
- Run a script: `.\chatbot-env\Scripts\python.exe code\chatbot.py`

## Configuration

- The API key comes from `.env` at the repo root (`ANTHROPIC_API_KEY`), loaded via `load_dotenv()`; `Anthropic()` then picks it up from the environment automatically. `load_dotenv()` searches upward from the script's directory, so scripts in `code/` find the root `.env`.
- `.env` is gitignored. Never print, log, or echo its values.
