# weechat-copy

Simple [WeeChat](https://weechat.org) plugin to copy previous messages to the clipboard, verbatim, without nicknames.

Designed to work with LLMs — makes it easy to grab multi-line markdown responses from agents and paste them elsewhere. Pairs well with [weechat-markdown](https://github.com/grepsuzette/weechat-markdown).

## Usage

```
/copy       → copies the last message
/copy 5     → copies the last 5 messages
```

## Install

Copy `copy.py` to your WeeChat python autoload directory, then `/script load copy.py`.

