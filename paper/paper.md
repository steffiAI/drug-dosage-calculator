---
title: 'Drug Concentration Calculator: a desktop tool for stock and working solution preparation in the laboratory'
tags:
  - Python
  - laboratory
  - pharmacology
  - dilution
  - cell culture
authors:
  - name: Stefanie Strasser
    orcid: 0000-0003-3968-1192
    affiliation: 1
affiliations:
  - name: Independent researcher, Munich, Germany
    index: 1
date: 20 December 2026
bibliography: paper.bib
---

# Summary

The Drug Concentration Calculator is a desktop application that calculates how to prepare stock solutions from powdered compounds and how to dilute those stocks to working concentrations. The user enters the drug, the target concentration, the volume and the solvent. The application returns the mass to weigh or the volume to pipette, together with a step-by-step protocol. Molecular weights can be looked up by drug name or CAS number through the PubChem REST interface [@kim2025pubchem]. Every calculation is saved to a searchable history, and any selection of calculations can be exported as a print-ready PDF protocol. The graphical interface is built with CustomTkinter [@schimansky_customtkinter] and is distributed as source code under the MIT license, together with a packaged Windows executable.

# Statement of need

Preparing stock and working solutions is one of the most frequent tasks in pharmacology and cell biology labs, and it is also a common source of error. Units differ between protocols (M, mM, µM, nM and L, mL, µL), molecular weights must be found in a database, and a wrong factor of 1000 can invalidate an experiment. Lab members often do these calculations by hand or in ad hoc spreadsheets that are not shared or documented.

The Drug Concentration Calculator addresses this in three ways. It removes unit conversion from the user's head, because all concentration and volume units are handled internally. It looks up molecular weights directly, so the value used is traceable. And it keeps a history of every calculation and produces a printable protocol, so that the preparation can be reproduced and checked by a colleague. The tool is intended for small and medium research groups that do not have access to commercial laboratory information management systems.

# State of the field

General-purpose spreadsheets and online molarity calculators cover single calculations, but they do not store a searchable calculation history, do not provide printable protocols for several preparations at once, and do not link molecular weights to a database lookup. Laboratory information management systems offer such features but are usually costly and oriented toward larger organisations. The present tool is deliberately small and free, and it can be run locally without sending laboratory data to a server.

# Software design

The application is written in Python 3.11 [@python3] and uses Tkinter with CustomTkinter [@schimansky_customtkinter] for the interface, Pillow [@pillow] to load the interface icons, PubChemPy [@swain2017pubchempy] for the PubChem lookup and ReportLab [@reportlab] to generate the PDF protocols.

Three design decisions shape the tool. First, the calculation functions are kept in a separate module (`src/calculators.py`) that has no graphical dependencies. They can be reused in scripts or other interfaces, and they are tested independently of the interface. Second, the tool works locally. Calculation history and user preferences are stored as JSON files on the user's computer, and molecular weights retrieved from PubChem are cached, so that repeated lookups also work without a network connection. No laboratory data leaves the computer. Third, every calculation becomes a record: it is stored with its inputs and outputs, can be searched later, and can be exported together with other calculations as a PDF protocol (`src/pdf_export.py`) for the lab notebook or for a colleague to check.

The core relationship for a stock solution is

$$m = c \cdot V \cdot M_r$$

where $m$ is the mass of powder, $c$ the target molar concentration, $V$ the volume and $M_r$ the molecular weight. For a working solution, the dilution follows $c_1 V_1 = c_2 V_2$, and the volume of stock to add is returned in the same units as the input.

Dependencies are managed with uv [@uv] and locked in `uv.lock`, which makes installations reproducible. Unit tests in `tests/` check the calculations against worked examples, equivalent unit combinations and the dilution relationship, and run automatically on Windows, macOS and Linux through GitHub Actions; further tests cover the PubChem interface, lookup errors and the PDF export. Standalone Windows and macOS applications are built with PyInstaller [@pyinstaller], the macOS build through a GitHub Actions workflow. The source code is available at <https://github.com/steffiAI/drug-dosage-calculator> under the MIT license.

# Research impact statement

The tool grew out of compound screening work in a cell biology laboratory at Helmholtz Munich, where many stock and working solutions had to be prepared for each screen. It was presented at the EMBO Scientists' Forum 2026. A pilot programme with research groups in Munich is being set up to collect feedback from daily laboratory use, and laboratories that use the tool can report this through a dedicated form in the repository.

<!-- TODO before submission: name the pilot labs that confirmed use (with their permission) and describe how they use it. -->

# AI usage disclosure

Generative AI was used during development and writing. Claude Code with Claude Sonnet 4.5 (Anthropic) was used between November 2025 and January 2026 for code generation, refactoring and the migration of the interface to CustomTkinter. Claude (claude.ai, Anthropic), including Claude Opus 5.5, was used in 2026 for code generation, writing and extending the test suite, the build and documentation workflows, and drafting and copy-editing this paper. Claude Design (Anthropic) was used to design the interface icons, and Gemini (Google) to create the app icon. The author made the core design decisions, reviewed, edited and validated all AI-assisted code and text, and takes full responsibility for the software and the manuscript.

# Conflict of interest

The author runs a consulting business (The AI Alchemist) and is preparing to found a company in laboratory automation (Athelas Apothecary). The Drug Concentration Calculator is not a product of either and remains free and open source under the MIT license.

# Acknowledgements

The idea for this tool arose during my bachelor's thesis in the lab of Kamyar Hadian at Helmholtz Munich. I thank him and the whole lab for their support, and Michael Groll (Technical University of Munich) for supervising the thesis. This work received no specific funding.

# References
