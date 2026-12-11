"""Closed-set enumerations — the shared vocabulary of the layer."""

# =============================================================================
# Copyright (c) 2026 Genesis Corp. All rights reserved.
#
# Project:      Lattinus
# Module:       Data Ingestion
# Component:    Core Models
#
# File:         enums.py
# Description:  Defines the closed-set enumerations of the layer vocabulary.
#
# Maintainer:   Genesis Corp.
#
# License:      See LICENSE in the project root.
# =============================================================================

from __future__ import annotations

from enum import StrEnum


class Provider(StrEnum):
    """Canonical provider names.

    One member per orbital platform (PO) catalogued. Only platforms with
    ``Operational Status = ACTIVATED`` are listed; decommissioned, disabled and
    in-development POs are intentionally excluded.
    """

    # SAR Orbital Providers
    SENTINEL1_CSAR = "sentinel1_csar"
    BIOMASS_PSAR = "biomass_psar"
    NISAR_SAR = "nisar_sar"
    ICEYE_SAR = "iceye_sar"
    ALOS4_PALSAR3 = "alos4_palsar3"
    EOS04_CSAR = "eos04_csar"

    # MSI Orbital Providers
    SENTINEL2_MSI = "sentinel2_msi"
    LANDSAT89_MSI = "landsat89_msi"
    PLANETLABS_MSI = "planetlabs_msi"
    GCOMC_SGLI = "gcomc_sgli"
    AMAZONIA1_WFI = "amazonia1_wfi"
    CBERS4_MSI = "cbers4_msi"
    RESOURCESAT2_MSI = "resourcesat2_msi"
    SUOMI_NPP_MSI = "suomi_npp_msi"

    # vMSI Orbital Providers
    NASA_HLS_VMSI = "nasa_hls_vmsi"

    # VIIRS Orbital Providers
    SUOMI_NPP_VIIRS = "suomi_npp_viirs"

    # HSI Orbital Providers
    SENTINEL5P_TROPOMI = "sentinel5p_tropomi"
    ENMAP_HSI = "enmap_hsi"
    PRISMA_HSI = "prisma_hsi"
    ISS_EMIT_HSI = "iss_emit_hsi"
    PIXXEL_FIREFLY_HSI = "pixxel_firefly_hsi"
    FLEX_FLORIS = "flex_floris"

    # LiDAR Orbital Providers
    ICESAT2_ATLAS_LIDAR = "icesat2_atlas_lidar"
    ISS_GEDI_LIDAR = "iss_gedi_lidar"

    # MWR Orbital Providers
    SMAP_MWR = "smap_mwr"
    SMOS_MIRAS = "smos_miras"
    SENTINEL3_MWR = "sentinel3_mwr"
    GPM_MWR = "gpm_mwr"
    SNPP_ATMS = "snpp_atms"

    # TIR Orbital Providers
    ISS_ECOSTRESS_TIR = "iss_ecostress_tir"

    # GEO Orbital Providers
    GOESR_ABI_GLM = "goesr_abi_glm"
    HIMAWARI9_AHI = "himawari9_ahi"
    INSAT3DR_IMAGER_SOUNDER = "insat3dr_imager_sounder"
    INSAT3DS_IMAGER_SOUNDER = "insat3ds_imager_sounder"
    MTG_FCI_LI_IRS = "mtg_fci_li_irs"

    # ALT Orbital Providers
    SWOT_KARIN_ALT = "swot_karin_alt"

    # Multi-platform Orbital Providers
    NOAA20_MULTI = "noaa20_multi"
    NOAA21_MULTI = "noaa21_multi"
    GOSATGW_TANSO3_AMSR3 = "gosatgw_tanso3_amsr3"
    EARTHCARE_MSI = "earthcare_msi"


class AssetState(StrEnum):
    """Operational states of an asset.

    Transitions are monotonic, except ``RETRYING`` (which preserves the previous
    state) and an approved operational replay. See ``core.states`` for the
    transition map.
    """

    DISCOVERED = "DISCOVERED"
    STAGED = "STAGED"
    VALIDATED = "VALIDATED"
    PERSISTED = "PERSISTED"
    PUBLISHED = "PUBLISHED"
    RETRYING = "RETRYING"
    QUARANTINED = "QUARANTINED"
    FAILED = "FAILED"


class AssetTier(StrEnum):
    """Storage tiers the Ingestion layer references.

    ``silver`` and ``gold`` are out of scope for the Ingestion layer.
    """

    STAGING = "staging"
    BRONZE = "bronze"


class ContentFormat(StrEnum):
    """Asset formats declared by adapters."""

    GEOTIFF = "GeoTIFF"
    COG = "COG"
    HDF5 = "HDF5"
    NETCDF = "NetCDF"
    SLC = "SLC"


class QualityGate(StrEnum):
    """Minimum quality gates applied before persistence."""

    CHECKSUM = "checksum"
    FORMAT = "format"
    REQUIRED_VARIABLES = "required_variables"
    MINIMAL_METADATA = "minimal_metadata"
    CLOUD_COVER = "cloud_cover"
    SIZE_LIMITS = "size_limits"


class CheckSeverity(StrEnum):
    """Severity of a quality check (fail loud: a ``block`` failure stops the asset)."""

    BLOCK = "block"
    WARN = "warn"


class CheckStatus(StrEnum):
    """Outcome of a single quality check."""

    PASS = "pass"
    FAIL = "fail"
    WARN = "warn"
    SKIPPED = "skipped"


class StorageErrorCode(StrEnum):
    """Error codes of the Storage boundary."""

    INVALID_REQUEST = "INVALID_REQUEST"
    QUALITY_REJECTED = "QUALITY_REJECTED"
    UNAUTHORIZED = "UNAUTHORIZED"
    RATE_LIMITED = "RATE_LIMITED"
    TIMEOUT = "TIMEOUT"
    UNAVAILABLE = "UNAVAILABLE"
    CONFLICT = "CONFLICT"


# Everything else is non-retryable until the caller changes the input.
RETRYABLE_STORAGE_ERRORS: frozenset[StorageErrorCode] = frozenset(
    {StorageErrorCode.RATE_LIMITED, StorageErrorCode.TIMEOUT, StorageErrorCode.UNAVAILABLE}
)
