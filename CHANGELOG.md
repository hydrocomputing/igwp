# Changelog

## 0.3.1

* Python 3.11 and 3.12 are supported
* PyPI also has a source archive

## 0.3.0

* Temperatures are calculated with the best-estimate climate parameters of the IPCC's
  AR6. The largest warming by methane from 1900 to 2100, relative to 1900, is up to
  0.03 K higher than before. GWP, GWP*, and IGWP are unchanged.

## 0.2.0

* The parameter `delt` of `make_gwps()` and `make_gwps_improved()` sets the time
  difference for GWP* and IGWP. Before, these functions always used 20 years, which is
  still the default.
* `delt` must be at least 1

## 0.1.0

* Temperatures are calculated with FaIR 2. They differ from igwp 0.0.1 by less than
  0.0001 K. GWP, GWP*, and IGWP are unchanged.
* The plots work with pandas 3
* Python 3.13 or newer is required
* The documentation is on [Read the Docs](https://igwp.readthedocs.io)
* The license of the data files is stated: Apache License 2.0
