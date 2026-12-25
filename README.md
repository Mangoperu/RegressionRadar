# RegressionRadar

Spots a broken software update early by reading user bug reports, grouping the ones about the same problem, and warning engineers with links as proof.

A *regression* is something that worked before and broke after an update.

> Student project, not connected to Microsoft. It only reads public [VS Code issues](https://github.com/microsoft/vscode/issues) and never posts to them.

## Status

Just started. Nothing is built yet, and there are no results to report.

## Planned design

```
New report -> Cleaner -> Finder -> Judge -> Grouper -> Alarm -> Reporter
```

| Part | Job |
|---|---|
| Collector | Downloads new reports |
| Cleaner | Removes template text, keeps error messages and versions |
| Finder | Searches older reports for similar ones (RAG) |
| Judge | Uses an LLM to decide if two reports describe the same problem |
| Grouper | Joins matching reports into one problem |
| Alarm | Notices when a group grows faster than usual |
| Reporter | Writes a short incident report with links |

## Roadmap

- [ ] Version 1: repeat finder with a measured score
- [ ] Version 2: early alarm with incident reports
- [ ] Version 3: live service with hourly updates
