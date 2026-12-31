# Architecture

## System Architecture

```{mermaid}
flowchart TD
    CLI["Command-Line Interface"] --> APP["Application Layer"]
    API["Python API"] --> APP
    APP --> PROC["Identifier Processing"]
    APP --> REG["Registry Resolution"]
    PROC --> VAL["Normalization and Validation"]
    PROC --> CLASS["Structural Classification"]
    REG --> INFRA["Registry Infrastructure"]
    INFRA --> DATA[("Local Registry Data")]
    APP --> REP["Reporting"]
    REP --> REND["Output Renderers"]
    REND --> TEXT["Text"]
    REND --> JSON["JSON"]
    REND --> CSV["CSV"]
    REND --> RAW["Raw"]
```

## CLI Command Registration and Dispatch
```{mermaid}
flowchart TD
    MAIN["CLI Entry Point"] --> BUILD["build_parser()"]
    BUILD --> ROOT["ArgumentParser"]

    ROOT --> INSPECT["inspect"]
    ROOT --> WHOIS["whois"]
    ROOT --> FORMAT["format"]
    ROOT --> VALIDATE["validate"]
    ROOT --> OTHER["Other Commands"]

    INSPECT --> FAMILY["RegistryFamily"]
    FAMILY --> MAC["mac"]
    FAMILY --> PROTO["protocol"]
    FAMILY --> UC["ip_ucast"]
    FAMILY --> MC["ip_mcast"]

    MAC --> DISPATCH["dispatch()"]
    PROTO --> DISPATCH
    UC --> DISPATCH
    MC --> DISPATCH
```

## Identifier Processing
```{mermaid}
flowchart TD
    INPUT["Raw Input"] --> NORM["Normalization"]

    NORM --> SEP["Separator Handling"]
    NORM --> AFFIX["Affix Handling"]
    NORM --> TYPO["Typographical Tolerance"]

    SEP --> VALID["Validation"]
    AFFIX --> VALID
    TYPO --> VALID

    VALID --> RESULT{"Validation Result"}

    RESULT -->|Valid| CLASS["Structural Classification"]
    RESULT -->|Invalid| DIAG["Validation Diagnostics"]

    CLASS --> ANALYSIS["Identifier Analysis"]
```

## Registry Synchronization
```{mermaid}
sequenceDiagram
    autonumber

    participant A as Application
    participant R as Registry Infrastructure
    participant L as Local Registry Data
    participant U as Upstream Registry

    A->>R: Request registry data
    R->>L: Inspect local data and metadata

    alt Synchronization required
        R->>U: Request updated registry data
        U-->>R: Registry data
        R->>L: Update local registry
    else Local data is current
        Note over R,L: Reuse existing registry data
    end

    R->>L: Access registry
    L-->>R: Registry records
    R-->>A: Registry data
```
## Presentation Architecutre
```{mermaid}
flowchart LR
    ANALYSIS["Analysis Results"] --> REPORT["Report"]

    REPORT --> SECTION["Sections"]
    SECTION --> ITEM["Items"]
    SECTION --> TABLE["Tables"]

    REPORT --> RENDER["Renderer"]

    RENDER --> TEXT["Text"]
    RENDER --> JSON["JSON"]
    RENDER --> CSV["CSV"]
    RENDER --> RAW["Raw"]
```

## Filesystem

```text
gitrepo\SRC\ETHERLYZER
|   bootstrap.py
|   exceptions.py
|   py.typed
|   __init__.py
|   __main__.py
|   
+---application
|   |   __init__.py
|   |   
|   +---api
|   |       __init__.py
|   |       
|   +---cli
|   |   |   fmt_helper.py
|   |   |   multiline_stdin.py
|   |   |   parser.py
|   |   |   __init__.py
|   |   |   
|   |   +---commands
|   |   |   |   extract.py
|   |   |   |   format.py
|   |   |   |   identify.py
|   |   |   |   registries.py
|   |   |   |   stdin_resolver.py
|   |   |   |   synchronize.py
|   |   |   |   translate.py
|   |   |   |   __init__.py
|   |   |   |   
|   |   |   +---inspect
|   |   |   |   |   common.py
|   |   |   |   |   ethertype.py
|   |   |   |   |   identifier.py
|   |   |   |   |   ip_mcast.py
|   |   |   |   |   ip_unicast.py
|   |   |   |   |   macaddr_router.py
|   |   |   |   |   macaddr_uaa_ig.py
|   |   |   |   |   registration.py
|   |   |   |   |   router.py
|   |   |   |   |   __init__.py
|   |   |   |   |   
|   |   |   |           
|   |   |           
|   |           
|   +---services
|   |   |   ethertype.py
|   |   |   mac.py
|   |   |   registry.py
|   |   |   __init__.py
|   |   |   
|   |           
|           
+---config
|   |   dirs.py
|   |   knobs.py
|   |   __init__.py
|   |   
|           
+---core
|   |   filter.py
|   |   types.py
|   |   __init__.py
|   |   
|   +---interpretation
|   |   |   __init__.py
|   |   |   
|   |   +---ethertype
|   |   |   |   classifier.py
|   |   |   |   __init__.py
|   |   |   |   
|   |   |           
|   |   +---ip
|   |   |       address.py
|   |   |       __init__.py
|   |   |       
|   |   +---mac
|   |   |   |   allocation_analysis.py
|   |   |   |   classifier.py
|   |   |   |   constants.py
|   |   |   |   extraction.py
|   |   |   |   formatting.py
|   |   |   |   format_attribution.py
|   |   |   |   inspection.py
|   |   |   |   normalization.py
|   |   |   |   translation.py
|   |   |   |   utils.py
|   |   |   |   validation.py
|   |   |   |   __init__.py
|   |   |   |   
|   |   |           
|   |           
|           
+---domain
|   |   __init__.py
|   |   
|   +---entry
|   |   |   base.py
|   |   |   ethertype.py
|   |   |   ip.py
|   |   |   mac.py
|   |   |   __init__.py
|   |   |   
|   |           
|           
+---infrastructure
|   |   __init__.py
|   |   
|   +---index
|   |   |   builder.py
|   |   |   contract.py
|   |   |   store.py
|   |   |   __init__.py
|   |   |   
|   |   +---implementation
|   |   |   |   ethertype.py
|   |   |   |   identifier.py
|   |   |   |   mac_allocation.py
|   |   |   |   vendor.py
|   |   |   |   __init__.py
|   |   |   |   
|   |   |           
|   |           
|   +---registry
|   |   |   cache.py
|   |   |   downloader.py
|   |   |   family.py
|   |   |   parser.py
|   |   |   provider.py
|   |   |   registry_source.py
|   |   |   __init__.py
|   |   |   
|   |           
|           
+---presentation
|   |   __init__.py
|   |   
|   +---reporting
|   |   |   model.py
|   |   |   renders.py
|   |   |   __init__.py
|   |   |   
|   |   +---renderers
|   |   |   |   csv.py
|   |   |   |   json.py
|   |   |   |   raw.py
|   |   |   |   text.py
|   |   |   |   __init__.py
|   |   |   |   
|   |   |           
|   |           
|           
```
