# Exhibitr Send

A free desktop app for poultry breeders to quote and buy USPS shipping labels through their own EasyPost account, with live-animal rules built in. Windows and Mac.

**Status:** early development. Not ready to use yet.

## How it works
- You use your own EasyPost account. Your key stays on your computer, in the Windows Credential Manager or the macOS Keychain.
- Labels are paid from your own EasyPost wallet. Exhibitr never sees or handles your postage money.
- No accounts, no servers and no data collected. The app talks only to EasyPost and checks GitHub for updates.

## Please read
Exhibitr Send is provided as is, under the MIT license. You pay for your own postage, and you are responsible for following USPS rules for shipping live animals. Exhibitr is not affiliated with EasyPost or the United States Postal Service.

## Support
- Bugs: open an issue on this repository.
- A setup guide is coming with the first release.

## For developers
```
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt   # Windows: .venv\Scripts\pip
python -m exhibitr_send                          # opens the app
python -m pytest -q                              # runs the tests
```
The app listens on 127.0.0.1 only, on a random port, and every request is checked against a token made fresh at each launch (`exhibitr_send/security.py`).
