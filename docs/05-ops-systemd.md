# Ops - systemd Services

## Goal

Auto-start both nodes on boot and keep them running.

## Service units

- `systemd/vision-node.service`
- `systemd/cognitive-node.service`

## Install

```bash
sudo cp systemd/vision-node.service /etc/systemd/system/
sudo cp systemd/cognitive-node.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable vision-node.service cognitive-node.service
sudo systemctl start vision-node.service cognitive-node.service
```

## Operations

- `sudo systemctl status vision-node.service`
- `sudo systemctl status cognitive-node.service`
- `journalctl -u vision-node.service -f`
- `journalctl -u cognitive-node.service -f`

## Restart policy

- Services are configured with `Restart=always` and short backoff.
- Logs are in `journald`; optionally add file logging when stabilizing.
