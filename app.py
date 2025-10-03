import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime
import os
import json
from services.ai_service import AIService
from services.legal_service import LegalService
from database.legal_db import LegalDatabase
from database.case_db import CaseDatabase
from utils.document_processor import DocumentProcessor
from utils.language_utils import LanguageUtils
from data.emergency_contacts import EmergencyContacts
from services.retrieval_service import RetrievalService

# Page configuration
st.set_page_config(
    page_title="LegalGuide India - AI-Powered Legal Assistance",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize services
@st.cache_resource
def initialize_services():
    legal_db = LegalDatabase()
    case_db = CaseDatabase()
    ai_service = AIService()
    legal_service = LegalService()
    doc_processor = DocumentProcessor()
    lang_utils = LanguageUtils()
    emergency_contacts = EmergencyContacts()
    retrieval = RetrievalService()
    
    return {
        'legal_db': legal_db,
        'case_db': case_db,
        'ai_service': ai_service,
        'legal_service': legal_service,
        'doc_processor': doc_processor,
        'lang_utils': lang_utils,
        'emergency_contacts': emergency_contacts,
        'retrieval': retrieval,
    }

services = initialize_services()

# Session state initialization
if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'case_details' not in st.session_state:
    st.session_state.case_details = {}
if 'user_type' not in st.session_state:
    st.session_state.user_type = 'citizen'

def main():
    # Language selector
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        language = st.selectbox(
            "Language / भाषा",
            options=['en', 'hi'],
            format_func=lambda x: "English" if x == 'en' else "हिंदी",
            index=0 if st.session_state.language == 'en' else 1
        )
        st.session_state.language = language

    # Title
    title_text = services['lang_utils'].get_text('app_title', st.session_state.language)
    st.title(title_text)
    
    # Disclaimer
    disclaimer_text = services['lang_utils'].get_text('disclaimer', st.session_state.language)
    st.warning(disclaimer_text)

    # User type selection
    user_type = st.sidebar.selectbox(
        services['lang_utils'].get_text('user_type', st.session_state.language),
        options=['citizen', 'advocate'],
        format_func=lambda x: services['lang_utils'].get_text(f'user_type_{x}', st.session_state.language)
    )
    st.session_state.user_type = user_type

    # Main navigation
    if user_type == 'citizen':
        citizen_interface()
    else:
        advocate_interface()

def citizen_interface():
    tabs = st.tabs([
        services['lang_utils'].get_text('tab_guidance', st.session_state.language),
        services['lang_utils'].get_text('tab_document_analysis', st.session_state.language),
        services['lang_utils'].get_text('tab_law_comparison', st.session_state.language),
        services['lang_utils'].get_text('tab_resources', st.session_state.language),
        services['lang_utils'].get_text('tab_emergency', st.session_state.language)
    ])

    with tabs[0]:
        legal_guidance_tab()
    
    with tabs[1]:
        document_analysis_tab()
    
    with tabs[2]:
        law_comparison_tab()
    
    with tabs[3]:
        resources_tab()
    
    with tabs[4]:
        emergency_tab()

def advocate_interface():
    tabs = st.tabs([
        services['lang_utils'].get_text('tab_case_search', st.session_state.language),
        services['lang_utils'].get_text('tab_law_database', st.session_state.language),
        services['lang_utils'].get_text('tab_case_management', st.session_state.language),
        services['lang_utils'].get_text('tab_ai_research', st.session_state.language)
    ])

    with tabs[0]:
        case_search_tab()
    
    with tabs[1]:
        law_database_tab()
    
    with tabs[2]:
        case_management_tab()
    
    with tabs[3]:
        ai_research_tab()

def legal_guidance_tab():
    st.header(services['lang_utils'].get_text('legal_guidance_header', st.session_state.language))
    
    # Case category selection
    categories = services['legal_service'].get_case_categories()
    selected_category = st.selectbox(
        services['lang_utils'].get_text('select_category', st.session_state.language),
        options=list(categories.keys()),
        format_func=lambda x: services['lang_utils'].get_text(f'category_{x}', st.session_state.language)
    )
    
    # Case details input
    case_description = st.text_area(
        services['lang_utils'].get_text('case_description', st.session_state.language),
        height=150,
        placeholder=services['lang_utils'].get_text('case_description_placeholder', st.session_state.language)
    )
    
    # Additional details
    col1, col2 = st.columns(2)
    with col1:
        urgency = st.selectbox(
            services['lang_utils'].get_text('urgency_level', st.session_state.language),
            ['low', 'medium', 'high', 'emergency'],
            format_func=lambda x: services['lang_utils'].get_text(f'urgency_{x}', st.session_state.language)
        )
    
    with col2:
        state = st.selectbox(
            services['lang_utils'].get_text('state', st.session_state.language),
            services['legal_service'].get_indian_states()
        )
    
    if st.button(services['lang_utils'].get_text('get_guidance', st.session_state.language)):
        if case_description:
            with st.spinner(services['lang_utils'].get_text('analyzing_case', st.session_state.language)):
                # AI-powered case analysis
                context = services['retrieval'].retrieve_context(
                    query_text=f"{selected_category} {case_description}",
                    category=selected_category,
                )
                analysis = services['ai_service'].analyze_case(
                    category=selected_category,
                    description=case_description,
                    urgency=urgency,
                    state=state,
                    language=st.session_state.language,
                    retrieval_context=context,
                )
                
                if analysis:
                    display_legal_guidance(analysis)
                    
                    # Save case for future reference
                    case_id = services['case_db'].save_case({
                        'category': selected_category,
                        'description': case_description,
                        'urgency': urgency,
                        'state': state,
                        'analysis': analysis,
                        'timestamp': datetime.now().isoformat()
                    })
                    
                    st.success(f"Case saved with ID: {case_id}")
        else:
            st.error(services['lang_utils'].get_text('enter_case_details', st.session_state.language))

def display_legal_guidance(analysis):
    st.subheader(services['lang_utils'].get_text('legal_guidance_result', st.session_state.language))
    
    # Display categorization
    if 'category' in analysis:
        st.info(f"**{services['lang_utils'].get_text('identified_category', st.session_state.language)}:** {analysis['category']}")
    
    # Display applicable laws
    if 'applicable_laws' in analysis:
        st.subheader(services['lang_utils'].get_text('applicable_laws', st.session_state.language))
        for law in analysis['applicable_laws']:
            st.write(f"• {law}")

    # Citations block (if provided by model)
    if 'citations' in analysis and analysis['citations']:
        st.subheader('📎 Citations')
        for cite in analysis['citations']:
            # Expect optional fields: type (law/precedent), title/section/citation/url
            parts = []
            if isinstance(cite, dict):
                title = cite.get('title') or cite.get('case_title') or cite.get('law_name') or 'Source'
                meta = []
                if cite.get('section_number'): meta.append(f"Sec {cite['section_number']}")
                if cite.get('citation'): meta.append(cite['citation'])
                if cite.get('court'): meta.append(cite['court'])
                if cite.get('judgment_date'): meta.append(cite['judgment_date'])
                if cite.get('url'): meta.append(cite['url'])
                parts.append(f"**{title}**" + (f" — {' | '.join(meta)}" if meta else ""))
            else:
                parts.append(str(cite))
            st.write(" • " + "".join(parts))
    
    # Display step-by-step guidance
    if 'steps' in analysis:
        st.subheader(services['lang_utils'].get_text('step_by_step_guidance', st.session_state.language))
        for i, step in enumerate(analysis['steps'], 1):
            st.write(f"**{services['lang_utils'].get_text('step', st.session_state.language)} {i}:** {step}")
    
    # Display timeline
    if 'timeline' in analysis:
        st.subheader(services['lang_utils'].get_text('estimated_timeline', st.session_state.language))
        st.info(analysis['timeline'])
    
    # Display required documents
    if 'required_documents' in analysis:
        st.subheader(services['lang_utils'].get_text('required_documents', st.session_state.language))
        for doc in analysis['required_documents']:
            st.write(f"• {doc}")
    
    # Display costs
    if 'estimated_costs' in analysis:
        st.subheader(services['lang_utils'].get_text('estimated_costs', st.session_state.language))
        st.info(analysis['estimated_costs'])

def document_analysis_tab():
    st.header(services['lang_utils'].get_text('document_analysis_header', st.session_state.language))
    
    uploaded_file = st.file_uploader(
        services['lang_utils'].get_text('upload_document', st.session_state.language),
        type=['pdf', 'doc', 'docx', 'txt'],
        help=services['lang_utils'].get_text('supported_formats', st.session_state.language)
    )
    
    if uploaded_file is not None:
        with st.spinner(services['lang_utils'].get_text('processing_document', st.session_state.language)):
            # Process document
            document_content = services['doc_processor'].extract_text(uploaded_file)
            
            if document_content:
                # AI analysis of document
                analysis = services['ai_service'].analyze_document(
                    content=document_content,
                    language=st.session_state.language
                )
                
                if analysis:
                    st.subheader(services['lang_utils'].get_text('document_analysis_result', st.session_state.language))
                    
                    # Document type
                    if 'document_type' in analysis:
                        st.info(f"**{services['lang_utils'].get_text('document_type', st.session_state.language)}:** {analysis['document_type']}")
                    
                    # Key findings
                    if 'key_findings' in analysis:
                        st.subheader(services['lang_utils'].get_text('key_findings', st.session_state.language))
                        for finding in analysis['key_findings']:
                            st.write(f"• {finding}")
                    
                    # Legal compliance
                    if 'compliance_check' in analysis:
                        st.subheader(services['lang_utils'].get_text('compliance_check', st.session_state.language))
                        compliance = analysis['compliance_check']
                        
                        if compliance['status'] == 'compliant':
                            st.success(services['lang_utils'].get_text('document_compliant', st.session_state.language))
                        else:
                            st.warning(services['lang_utils'].get_text('compliance_issues', st.session_state.language))
                            for issue in compliance['issues']:
                                st.write(f"• {issue}")
                    
                    # Recommendations
                    if 'recommendations' in analysis:
                        st.subheader(services['lang_utils'].get_text('recommendations', st.session_state.language))
                        for rec in analysis['recommendations']:
                            st.write(f"• {rec}")
            else:
                st.error(services['lang_utils'].get_text('document_processing_error', st.session_state.language))

def law_comparison_tab():
    st.header(services['lang_utils'].get_text('law_comparison_header', st.session_state.language))
    
    st.info(services['lang_utils'].get_text('law_comparison_info', st.session_state.language))
    
    # Select law category for comparison
    law_categories = ['criminal', 'civil_procedure', 'evidence']
    selected_law_category = st.selectbox(
        services['lang_utils'].get_text('select_law_category', st.session_state.language),
        options=law_categories,
        format_func=lambda x: services['lang_utils'].get_text(f'law_category_{x}', st.session_state.language)
    )
    
    # Search for specific provision
    search_term = st.text_input(
        services['lang_utils'].get_text('search_provision', st.session_state.language),
        placeholder=services['lang_utils'].get_text('search_placeholder', st.session_state.language)
    )
    
    if st.button(services['lang_utils'].get_text('compare_laws', st.session_state.language)):
        comparison = services['legal_service'].compare_old_new_laws(
            category=selected_law_category,
            search_term=search_term,
            language=st.session_state.language
        )
        
        if comparison:
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader(services['lang_utils'].get_text('old_law', st.session_state.language))
                st.write(comparison['old_law'])
            
            with col2:
                st.subheader(services['lang_utils'].get_text('new_law', st.session_state.language))
                st.write(comparison['new_law'])
            
            # Key differences
            if 'differences' in comparison:
                st.subheader(services['lang_utils'].get_text('key_differences', st.session_state.language))
                for diff in comparison['differences']:
                    st.write(f"• {diff}")

def resources_tab():
    st.header(services['lang_utils'].get_text('resources_header', st.session_state.language))
    
    # Government portals
    st.subheader(services['lang_utils'].get_text('government_portals', st.session_state.language))
    gov_portals = services['legal_service'].get_government_portals()
    
    for portal in gov_portals:
        st.write(f"🌐 [{portal['name']}]({portal['url']}) - {portal['description']}")
    
    # Legal aid organizations
    st.subheader(services['lang_utils'].get_text('legal_aid_organizations', st.session_state.language))
    legal_aid = services['legal_service'].get_legal_aid_organizations()
    
    for org in legal_aid:
        st.write(f"🏛️ **{org['name']}** - {org['description']}")
        if 'contact' in org:
            st.write(f"   📞 {org['contact']}")
        if 'website' in org:
            st.write(f"   🌐 [{org['website']}]({org['website']})")

def emergency_tab():
    st.header(services['lang_utils'].get_text('emergency_header', st.session_state.language))
    
    emergency_contacts = services['emergency_contacts'].get_all_contacts()
    
    # Emergency helplines
    st.subheader(services['lang_utils'].get_text('emergency_helplines', st.session_state.language))
    for contact in emergency_contacts['helplines']:
        st.error(f"🚨 **{contact['name']}**: {contact['number']} - {contact['description']}")
    
    # Legal emergency contacts
    st.subheader(services['lang_utils'].get_text('legal_emergency', st.session_state.language))
    for contact in emergency_contacts['legal']:
        st.warning(f"⚖️ **{contact['name']}**: {contact['number']} - {contact['description']}")
    
    # Women helplines
    st.subheader(services['lang_utils'].get_text('women_helplines', st.session_state.language))
    for contact in emergency_contacts['women']:
        st.info(f"👩 **{contact['name']}**: {contact['number']} - {contact['description']}")

def case_search_tab():
    st.header(services['lang_utils'].get_text('case_search_header', st.session_state.language))
    
    # Search filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        case_number = st.text_input(services['lang_utils'].get_text('case_number', st.session_state.language))
    
    with col2:
        court_name = st.text_input(services['lang_utils'].get_text('court_name', st.session_state.language))
    
    with col3:
        case_year = st.number_input(
            services['lang_utils'].get_text('case_year', st.session_state.language),
            min_value=1950,
            max_value=datetime.now().year,
            value=datetime.now().year
        )
    
    # Advanced search
    with st.expander(services['lang_utils'].get_text('advanced_search', st.session_state.language)):
        judge_name = st.text_input(services['lang_utils'].get_text('judge_name', st.session_state.language))
        party_name = st.text_input(services['lang_utils'].get_text('party_name', st.session_state.language))
        keywords = st.text_input(services['lang_utils'].get_text('keywords', st.session_state.language))
    
    if st.button(services['lang_utils'].get_text('search_cases', st.session_state.language)):
        search_params = {
            'case_number': case_number,
            'court_name': court_name,
            'case_year': case_year,
            'judge_name': judge_name,
            'party_name': party_name,
            'keywords': keywords
        }
        
        with st.spinner(services['lang_utils'].get_text('searching_cases', st.session_state.language)):
            results = services['legal_service'].search_cases(search_params)
            
            if results:
                st.subheader(f"{len(results)} {services['lang_utils'].get_text('cases_found', st.session_state.language)}")
                
                for case in results:
                    with st.expander(f"{case['title']} - {case['court']} ({case['year']})"):
                        st.write(f"**{services['lang_utils'].get_text('case_number', st.session_state.language)}:** {case['case_number']}")
                        st.write(f"**{services['lang_utils'].get_text('court', st.session_state.language)}:** {case['court']}")
                        st.write(f"**{services['lang_utils'].get_text('judge', st.session_state.language)}:** {case['judge']}")
                        st.write(f"**{services['lang_utils'].get_text('date', st.session_state.language)}:** {case['date']}")
                        st.write(f"**{services['lang_utils'].get_text('summary', st.session_state.language)}:** {case['summary']}")
                        
                        if st.button(f"{services['lang_utils'].get_text('view_full_case', st.session_state.language)}", key=case['case_number']):
                            display_full_case_details(case)
            else:
                st.info(services['lang_utils'].get_text('no_cases_found', st.session_state.language))

def display_full_case_details(case):
    st.subheader(services['lang_utils'].get_text('full_case_details', st.session_state.language))
    
    # Case information
    st.write(f"**{services['lang_utils'].get_text('case_title', st.session_state.language)}:** {case['title']}")
    st.write(f"**{services['lang_utils'].get_text('case_number', st.session_state.language)}:** {case['case_number']}")
    st.write(f"**{services['lang_utils'].get_text('court', st.session_state.language)}:** {case['court']}")
    st.write(f"**{services['lang_utils'].get_text('judge', st.session_state.language)}:** {case['judge']}")
    st.write(f"**{services['lang_utils'].get_text('date', st.session_state.language)}:** {case['date']}")
    
    # Full judgment
    if 'full_text' in case:
        st.subheader(services['lang_utils'].get_text('full_judgment', st.session_state.language))
        st.text_area(
            services['lang_utils'].get_text('judgment_text', st.session_state.language),
            value=case['full_text'],
            height=400,
            disabled=True
        )

def law_database_tab():
    st.header(services['lang_utils'].get_text('law_database_header', st.session_state.language))
    
    # Law category selection
    law_type = st.selectbox(
        services['lang_utils'].get_text('select_law_type', st.session_state.language),
        ['new_laws', 'legacy_laws'],
        format_func=lambda x: services['lang_utils'].get_text(x, st.session_state.language)
    )
    
    if law_type == 'new_laws':
        law_options = ['BNS', 'BNSS', 'BSA']
    else:
        law_options = ['IPC', 'CrPC', 'Evidence_Act']
    
    selected_law = st.selectbox(
        services['lang_utils'].get_text('select_specific_law', st.session_state.language),
        law_options
    )
    
    # Search within law
    search_section = st.text_input(
        services['lang_utils'].get_text('search_section', st.session_state.language),
        placeholder="e.g., Section 302, Article 21"
    )
    
    if st.button(services['lang_utils'].get_text('search_law', st.session_state.language)):
        law_content = services['legal_db'].get_law_content(selected_law, search_section)
        
        if law_content:
            st.subheader(f"{selected_law} - {search_section}")
            st.write(law_content['content'])
            
            if 'related_sections' in law_content:
                st.subheader(services['lang_utils'].get_text('related_sections', st.session_state.language))
                for section in law_content['related_sections']:
                    st.write(f"• {section}")

def case_management_tab():
    st.header(services['lang_utils'].get_text('case_management_header', st.session_state.language))
    
    # Create new case
    with st.expander(services['lang_utils'].get_text('create_new_case', st.session_state.language)):
        case_title = st.text_input(services['lang_utils'].get_text('case_title', st.session_state.language))
        client_name = st.text_input(services['lang_utils'].get_text('client_name', st.session_state.language))
        case_type = st.selectbox(
            services['lang_utils'].get_text('case_type', st.session_state.language),
            services['legal_service'].get_case_categories().keys()
        )
        case_description = st.text_area(services['lang_utils'].get_text('case_description', st.session_state.language))
        
        if st.button(services['lang_utils'].get_text('create_case', st.session_state.language)):
            if case_title and client_name:
                case_data = {
                    'title': case_title,
                    'client_name': client_name,
                    'case_type': case_type,
                    'description': case_description,
                    'created_date': datetime.now().isoformat(),
                    'status': 'active'
                }
                
                case_id = services['case_db'].create_advocate_case(case_data)
                st.success(f"Case created with ID: {case_id}")
            else:
                st.error(services['lang_utils'].get_text('fill_required_fields', st.session_state.language))
    
    # View existing cases
    st.subheader(services['lang_utils'].get_text('existing_cases', st.session_state.language))
    cases = services['case_db'].get_advocate_cases()
    
    if cases:
        for case in cases:
            with st.expander(f"{case['title']} - {case['client_name']}"):
                st.write(f"**{services['lang_utils'].get_text('case_type', st.session_state.language)}:** {case['case_type']}")
                st.write(f"**{services['lang_utils'].get_text('status', st.session_state.language)}:** {case['status']}")
                st.write(f"**{services['lang_utils'].get_text('created_date', st.session_state.language)}:** {case['created_date']}")
                st.write(f"**{services['lang_utils'].get_text('description', st.session_state.language)}:** {case['description']}")

def ai_research_tab():
    st.header(services['lang_utils'].get_text('ai_research_header', st.session_state.language))
    
    research_query = st.text_area(
        services['lang_utils'].get_text('research_query', st.session_state.language),
        height=150,
        placeholder=services['lang_utils'].get_text('research_placeholder', st.session_state.language)
    )
    
    research_type = st.selectbox(
        services['lang_utils'].get_text('research_type', st.session_state.language),
        ['case_law', 'statutory_interpretation', 'precedent_analysis', 'legal_strategy'],
        format_func=lambda x: services['lang_utils'].get_text(f'research_{x}', st.session_state.language)
    )
    
    if st.button(services['lang_utils'].get_text('conduct_research', st.session_state.language)):
        if research_query:
            with st.spinner(services['lang_utils'].get_text('conducting_research', st.session_state.language)):
                research_result = services['ai_service'].conduct_legal_research(
                    query=research_query,
                    research_type=research_type,
                    language=st.session_state.language
                )
                
                if research_result:
                    st.subheader(services['lang_utils'].get_text('research_results', st.session_state.language))
                    
                    # Key findings
                    if 'key_findings' in research_result:
                        st.subheader(services['lang_utils'].get_text('key_findings', st.session_state.language))
                        for finding in research_result['key_findings']:
                            st.write(f"• {finding}")
                    
                    # Relevant cases
                    if 'relevant_cases' in research_result:
                        st.subheader(services['lang_utils'].get_text('relevant_cases', st.session_state.language))
                        for case in research_result['relevant_cases']:
                            st.write(f"• {case}")
                    
                    # Legal provisions
                    if 'legal_provisions' in research_result:
                        st.subheader(services['lang_utils'].get_text('relevant_provisions', st.session_state.language))
                        for provision in research_result['legal_provisions']:
                            st.write(f"• {provision}")
                    
                    # Strategy recommendations
                    if 'strategy_recommendations' in research_result:
                        st.subheader(services['lang_utils'].get_text('strategy_recommendations', st.session_state.language))
                        for rec in research_result['strategy_recommendations']:
                            st.write(f"• {rec}")
        else:
            st.error(services['lang_utils'].get_text('enter_research_query', st.session_state.language))

if __name__ == "__main__":
    main()
