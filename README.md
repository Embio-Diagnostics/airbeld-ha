<div align="center">
  <img src="custom_components/airbeld/brand/logo.png" alt="airbeld™" width="200"/>

  # airbeld™ Integration for Home Assistant

  **Official Home Assistant integration for airbeld™ air quality monitoring devices**

  [![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)
  [![GitHub Release](https://img.shields.io/github/release/Embio-Diagnostics/airbeld-ha.svg)](https://github.com/Embio-Diagnostics/airbeld-ha/releases)
  [![License](https://img.shields.io/github/license/Embio-Diagnostics/airbeld-ha.svg)](LICENSE)

  Monitor your indoor air quality in real-time with temperature, humidity, PM2.5, CO2 sensors and more.

</div>

---

## Features

- **Real-time monitoring** of air quality metrics
- **OAuth2 authentication** via Auth0 - secure and easy setup
- **Automatic device discovery** - owned, shared and organization devices appear
  on the existing 180-second poll. Offline/stale devices show unavailable, and
  three complete inventory absences remove only this account's device and sensors.
- **Cloud-based updates** - no local network configuration needed
- **Rich sensor data**:
  - Temperature
  - Humidity
  - PM2.5 (particulate matter)
  - CO2 levels
  - VOC (Volatile Organic Compounds)
  - NOx (Nitrogen Oxides)

<!-- ha-marketplace:exclude-start -->
## Installation

### HACS custom repository

airbeld™ is not in the HACS catalog yet, so add it as a custom repository.

1. Ensure [HACS](https://hacs.xyz/) is installed
2. Open the repository in HACS:

   [![Open your Home Assistant instance and open the airbeld™ repository in HACS.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Embio-Diagnostics&repository=airbeld-ha&category=integration)

   Or do it by hand: in **HACS**, open the three-dot menu → **Custom repositories**,
   enter `https://github.com/Embio-Diagnostics/airbeld-ha`, choose the type
   **Integration** and click **Add**.
3. Open **airbeld™** in HACS and click **Download**
4. Restart Home Assistant

Once airbeld™ is listed in the catalog, you will be able to find it by searching
for "airbeld™" instead of adding the repository first.

### Manual Installation

1. Download the [latest release](https://github.com/Embio-Diagnostics/airbeld-ha/releases)
2. Extract the `airbeld` folder to your Home Assistant `config/custom_components/` directory
3. Restart Home Assistant
<!-- ha-marketplace:exclude-end -->

## Configuration

1. Go to **Settings** → **Devices & Services**
2. Click **"+ Add Integration"**
3. Search for **"airbeld™"**
4. Click on **airbeld™** and follow the OAuth2 authentication flow
5. Log in with your airbeld™ account
6. Your devices will appear automatically!

## Removing the integration

1. Go to **Settings** → **Devices & Services** and open **airbeld™**
2. Open the three-dot menu of the airbeld™ entry and click **Delete**. This removes
   its devices and sensors from Home Assistant; your airbeld™ account and devices
   are not changed.
3. To remove the files as well: in **HACS**, open **airbeld™**, then the three-dot
   menu → **Remove**. For a manual installation, delete
   `config/custom_components/airbeld/` instead.
4. Restart Home Assistant

## Supported Devices

- All airbeld™ air quality monitor models

## Requirements

- Home Assistant 2025.10.0 or newer (test endpoints: 2025.10.0 and 2026.10.1;
  see [compatibility record](docs/ha-compatibility.md))
- airbeld™ account with registered devices
- Internet connection (cloud-based integration)

## Troubleshooting

### Upgrading from v0.1.2
- Older Home Assistant installations must stay on v0.1.3 (the v1 integration, with the SDK held below 1.0); v0.1.2 breaks once SDK 1.0.0 is installed.
- Version 1.0.0 uses API v2 and real PKCE sign-in. If asked to reauthenticate,
  use the original account; signing in as another account is refused.
- Ordinary sensors migrate in place: their entity IDs, custom names, areas,
  disabled state and history remain. Unresolved legacy devices are left untouched
  and unavailable; a repair offers explicit removal.
- Different accounts each get their own device rows and sensors, including shared
  devices. For duplicate entries of the same account/environment, only the oldest
  loads; later entries get a repair notice.
- The original VOC/NOx AQI sensors are disabled once, during the upgrade, with
  history intact. If you enable one again, it stays enabled. New VOC/NOx index
  sensors have separate entity IDs and fresh statistics (the one exception to
  entity-ID preservation). PM4 retains its statistic with the correct PM4 class.

### Integration not found after installation
- Restart Home Assistant completely (not just reload integrations)
- Check that files are in `config/custom_components/airbeld/`
- Check Home Assistant logs for errors

### Authentication fails
- Verify your airbeld™ account credentials
- Check that your devices are registered in the airbeld™ app
- Ensure Home Assistant can reach the internet

### No devices appear
- Verify devices are online in the airbeld™ mobile app
- Try removing and re-adding the integration
- Check Home Assistant logs for API errors

For more issues, please [open an issue](https://github.com/Embio-Diagnostics/airbeld-ha/issues).

## Support

- **Issues**: [GitHub Issues](https://github.com/Embio-Diagnostics/airbeld-ha/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Embio-Diagnostics/airbeld-ha/discussions)
- **Documentation**: [DEVELOPMENT.md](DEVELOPMENT.md) (for developers)

## Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and [DEVELOPMENT.md](DEVELOPMENT.md) before submitting pull requests.

## License

This integration is licensed under the [MIT License](LICENSE).

---

<div align="center">

## About

<img src="images/EmbioDiagnostics.png" alt="Embio Diagnostics" width="120"/>

**airbeld™** is developed by [**Embio Diagnostics**](https://embiodiagnostics.eu), providing professional-grade air quality monitoring solutions for homes and businesses.

Learn more at [airbeld.com](https://airbeld.com)

</div>
