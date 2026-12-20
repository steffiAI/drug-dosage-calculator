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

# Implementation

The application is written in Python 3.11 [@python3] and uses Tkinter with CustomTkinter [@schimansky_customtkinter] for the interface, Pillow [@pillow] to load the interface icons, PubChemPy [@swain2017pubchempy] for the PubChem lookup and ReportLab [@reportlab] to generate the PDF protocols. The calculation functions are kept in a separate module (`src/calculators.py`) that has no graphical dependencies, so they can be reused and tested independently. Calculation history and user preferences are stored locally. PDF protocols are generated in `src/pdf_export.py`. Dependencies are managed with uv [@uv] and locked in `uv.lock`, which makes installations reproducible. Unit tests in `tests/` check the calculations against worked examples, equivalent unit combinations and the dilution relationship, and run automatically on Windows, macOS and Linux through GitHub Actions; further tests cover the PubChem interface. Standalone Windows and macOS applications are built with PyInstaller [@pyinstaller], the macOS build through a GitHub Actions workflow.

The core relationship for a stock solution is

$$m = c \cdot V \cdot M_r$$

where $m$ is the mass of powder, $c$ the target molar concentration, $V$ the volume and $M_r$ the molecular weight. For a working solution, the dilution follows $c_1 V_1 = c_2 V_2$, and the volume of stock to add is returned in the same units as the input.

# Use and availability

The source code is available at <https://github.com/steffiAI/drug-dosage-calculator> under the MIT license. Version 3.2.0 adds PDF export, multi-select export from the history, and adjustable font scaling. Pilot testing with research laboratories is planned to collect feedback from daily lab use.

# AI usage disclosure

Generative AI (Claude, Anthropic) was used to help write and test the source code, to design the interface icons and to draft this paper. The app icon was created with Gemini (Google). The author designed the tool, reviewed all code and text, and takes full responsibility for the software and the manuscript.

# Acknowledgements

The idea for this tool arose during my bachelor's thesis in the lab of Kamyar Hadian at Helmholtz Munich. I thank him and the whole lab for their support, and Michael Groll (Technical University of Munich) for supervising the thesis.

# References
