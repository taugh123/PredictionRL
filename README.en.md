<p align="center"><img src="assets/icone.png" width="96" alt=""></p>

# Rokka

> Rokka was called **Prediction RL** up to version 1.4.0: same program, same settings, same data.

[Français](README.md) · **English**

**Your chance to win, live, in Rocket League.** Free, no account, no ads.

When each ranked match kicks off, Rokka reads who is in the match and computes your chance of winning
from your history (your form of the day, and that of the players you already met today). During the match, the probability moves with the score and the clock, shown on top
of the game. At the end, the result is recorded automatically and the model learns from your games.

> Unofficial fan project, **not affiliated with Psyonix or Epic Games**. It uses the game's
> official [Stats API](https://www.rocketleague.com/developer/stats-api): nothing is injected into Rocket League,
> no risk for your account.

## Install

1. Download `Rokka-Setup-x.y.z.exe` from **[rokkagg.com](https://rokkagg.com)**: the site only serves
   an installer whose publisher signature has been checked. It is also in the [Releases](../../releases/latest).
   Never install a Rokka received any other way.
2. Run it. Windows may show **"Windows protected your PC"**: the app isn't code-signed (a certificate costs money,
   like for many free tools, BakkesMod included). Click **More info → Run anyway**. Every installer comes with its SHA-256
   checksum (`.sha256`) and is signed by the publisher (`.sig`): the installed program refuses any update without that signature.
3. That's it. Like BakkesMod, **launch Rokka before playing** (desktop shortcut or Start menu): its icon
   appears next to the clock, it waits for Rocket League in the background and updates itself (when the game is
   closed). It can also start with Windows (right-click the icon).

On first launch it enables the game's Stats API (if Rocket League was already open, restart it once).

## How to use

Launch Rokka, then a match: nothing else to do.

| | |
|---|---|
| **Icon next to the clock** | click: menu; right-click: start with Windows, help, copy diagnostics, quit. The tooltip shows whether the game is detected. Windows 11 first hides it under the "^" arrow: drag it to the taskbar to keep it visible |
| **Overlay** | a ring cut in two (your part and theirs) with the live probability during matches and, under it, the reason for its latest move (“+4% Shot”, “−12% Goal danger”, “Last minute”). You place it in one of the 9 screen zones with the “Place” button in the menu (mouse, or keys 1 to 9; Enter confirms, Esc cancels) |
| **Notifications** | a capsule at the top left that fades by itself: launch, update found, ready, installed |
| **F2** (F3 if BakkesMod is installed) | menu: **Match** (players, form of the day, why; from kickoff, the match table: who did what and who weighed the most), **Overlay** (place, size, opacity, what shows under the ring), **Prediction** (name, reactivity, models), **Application** (updates, language, startup, diagnostics) |
| **Ctrl+Shift+O** | hide / show the overlay |

**Display mode**: the overlay and the menu show in **windowed** or **borderless** mode. In *exclusive* fullscreen,
Windows doesn't let any window show on top of the game: use the Steam overlay instead
(**Shift+Tab** → web browser → `127.0.0.1:8765/overlay` → pin the window), which shows in game.

Only **ranked** games (1v1, 2v2, 3v3) are followed: predicted, shown and recorded. Nothing shows in unranked games.

## How reliable is it?

Honestly:

- **Before the match**, the app doesn't know the players' MMR (tracker.gg is no longer called): everyone counts as
  the same level, and only the form of the day, games in a row, your personal bias and the time of day make a
  difference. So the pre-match stays close to 50% and barely beats chance: it's a starting point.
- **During the match**, the live probability (score + time left) is clearly more accurate than the pre-match one.
  It also reacts to scoring chances: on a shot or a ball hit towards goal, it moves for a few seconds, then goes back
  if nothing happens. During a real scoring chance, the number in the ring blends in the chance of scoring within 3 seconds:
  at that moment it is no longer strictly a chance of winning.
- Rocket League is very random: at 70%, you still lose 3 times out of 10.

## Privacy

Everything stays on your PC (`%APPDATA%\PredictionRL`): history, model, settings. Nothing is sent anywhere except
to GitHub (update check). No account, no
telemetry.

## Common issues

- **Nothing shows up**: are you in exclusive fullscreen? (see *Display mode*). Otherwise, check the log:
  `%APPDATA%\PredictionRL\journal.log`.
- **"Rocket League not detected"** after a game update: the app re-enables the Stats API on its own; restart
  Rocket League.
- **Report a problem**: right-click the icon → "Copy diagnostics", then open an
  [issue](../../issues/new/choose) and paste it.
- **Uninstall**: Windows Settings → Apps → Rokka. Your data stays in `%APPDATA%\PredictionRL` (delete the
  folder to erase everything).

## License

Free, see [LICENSE](LICENSE). "Rocket League" is a trademark of Psyonix LLC.
