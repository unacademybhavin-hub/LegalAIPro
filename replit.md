# Overview

LegalGuide India is an AI-powered legal assistance application built with Streamlit that provides comprehensive legal guidance to Indian citizens and legal professionals. The system offers bilingual support (English/Hindi), case analysis using AI, document processing capabilities, and access to both legacy and new Indian laws (IPC vs BNS, CrPC vs BNSS, Evidence Act vs BSA). The application serves both general citizens seeking legal guidance and legal professionals managing cases.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Framework**: Streamlit web application with responsive layout
- **User Interface**: Tab-based navigation supporting dual user types (citizens and legal professionals)
- **Internationalization**: Built-in bilingual support with LanguageUtils for English and Hindi translations
- **State Management**: Streamlit session state for maintaining user context and case details
- **Page Configuration**: Wide layout with expandable sidebar for optimal user experience

## Backend Architecture
- **Service Layer Pattern**: Modular services including AIService, LegalService, DocumentProcessor
- **Database Layer**: SQLite-based dual database system (LegalDatabase for laws, CaseDatabase for cases)
- **AI Integration**: OpenAI GPT-5 integration for case analysis with fallback mechanisms
- **Document Processing**: Multi-format document support (PDF, DOCX, DOC, TXT) using PyPDF2 and python-docx

## Data Storage Solutions
- **Primary Database**: SQLite for local data persistence
- **Legal Database**: Structured storage for Indian laws, precedents, and law comparisons
- **Case Database**: Separate tables for citizen cases, advocate cases, and case updates
- **Data Models**: Comprehensive coverage of both legacy laws (IPC, CrPC, Evidence Act) and new laws (BNS, BNSS, BSA)

## Authentication and Authorization
- **User Classification**: Role-based interface switching between citizen and legal professional views
- **Session Management**: Streamlit session state for maintaining user preferences and case context
- **No Traditional Auth**: Simplified access model without user registration/login system

## External Dependencies
- **OpenAI API**: GPT-5 integration for AI-powered case analysis and legal guidance
- **Document Libraries**: PyPDF2 for PDF processing, python-docx for Word document handling
- **Database**: SQLite for lightweight, embedded database functionality
- **UI Framework**: Streamlit for rapid web application development
- **Data Processing**: Pandas for data manipulation and analysis

## Core Features
- **Case Analysis**: AI-powered analysis of legal cases with step-by-step guidance
- **Document Analysis**: Automated extraction and analysis of legal documents
- **Law Comparison**: Side-by-side comparison of old vs new Indian legal frameworks
- **Emergency Contacts**: Comprehensive database of legal helplines and emergency services
- **Bilingual Support**: Full application functionality in both English and Hindi
- **Legal Resources**: Access to legal databases, precedents, and procedural guidance