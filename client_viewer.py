import streamlit as st
import json
from pathlib import Path
from typing import Dict, List
import re

OUTCOME_COLORS = {
    'Knowledge Production': '#E3F2FD',
    'Development and Testing of Innovations': '#BBDEFB',
    'Improved Understanding of Climate and Food System Issues and Policy Solutions': '#90CAF9',
    'Equitable Partnerships and Networks': '#64B5F6',
    'Gender Equality and Inclusion Capacity': '#42A5F5',
    'Strengthening Diverse Southern Perspectives': '#2196F3',
    'Financial Resources Mobilized': '#1976D2',
    'Informing Policy': '#C8E6C9',
    'Informing Practice': '#A5D6A7',
    'Sustained Gender Equality and Inclusion Transformations': '#81C784',
    'Southern Voice and Leadership': '#66BB6A',
}

def load_summary_files(output_dir: Path) -> List[Dict]:
    summary_files = list(output_dir.glob('*_summary.json'))
    documents = []
    for file in summary_files:
        with open(file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            data['filepath'] = str(file)
            documents.append(data)
    return documents

def load_chunks_data(chunks_path: Path) -> Dict:
    with open(chunks_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def build_chunks_mapping(chunks_paths: List[Path]) -> tuple[Dict[str, Dict], Dict[str, str]]:
    all_chunks = {}
    doc_to_corpus = {}
    
    corpus_mapping = {
        'chunks.json': 'LVIF_PCRs',
        'chunks1.json': 'Unclassified_Cohort_PCRs_2022-2023',
        'chunks2.json': 'Unclassified_Cohort_PCRs_2024-2025'
    }
    
    for chunks_path in chunks_paths:
        if not chunks_path.exists():
            continue
        
        corpus_name = corpus_mapping.get(chunks_path.name, chunks_path.name)
        
        with open(chunks_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        chunks_list = data['chunks'] if isinstance(data, dict) else data
        
        for chunk in chunks_list:
            chunk_id = chunk.get('chunk_id')
            doc_id = chunk.get('document_id')
            if chunk_id:
                all_chunks[chunk_id] = chunk
            if doc_id:
                doc_to_corpus[doc_id] = corpus_name
    
    return all_chunks, doc_to_corpus

def highlight_quote_in_text(text: str, quote: str, color: str, quote_id: str) -> str:
    escaped_quote = re.escape(quote.strip())
    pattern = re.compile(escaped_quote, re.IGNORECASE | re.DOTALL)
    highlighted = pattern.sub(
        f'<mark id="{quote_id}" style="background-color: {color}; padding: 2px;">{quote.strip()}</mark>',
        text
    )
    return highlighted

def build_full_document_html(chunks: List[Dict], outcomes_by_chunk: Dict, active_instances: List = None) -> str:
    html_parts = []
    
    active_quotes = set()
    if active_instances:
        for inst in active_instances:
            active_quotes.add((inst['chunk_id'], inst['outcome_idx']))
    
    for chunk in chunks:
        chunk_id = chunk['chunk_id']
        
        heading_text = ' > '.join([h['text'] for h in chunk.get('heading_path', [])])
        pages = ', '.join(map(str, chunk.get('source_pages', [])))
        
        html_parts.append(f'''
        <div class="chunk-separator" id="chunk_{chunk_id}">
            <hr style="border: 2px solid #ccc; margin: 30px 0 10px 0;">
            <div style="background: #f0f0f0; padding: 10px; margin-bottom: 20px;">
                <strong>Chunk:</strong> {heading_text}<br>
                <strong>Pages:</strong> {pages}
            </div>
        </div>
        ''')
        
        content = chunk.get('content', '')
        
        if chunk_id in outcomes_by_chunk:
            for idx, outcome in enumerate(outcomes_by_chunk[chunk_id]):
                quote = outcome.get('quote', '')
                outcome_type = outcome.get('outcome_type', '')
                
                is_active = (chunk_id, idx) in active_quotes
                
                if is_active:
                    color = '#FFFF00'
                    extra_style = 'font-weight: bold; border: 3px solid #FF6B00;'
                else:
                    color = OUTCOME_COLORS.get(outcome_type, '#FFEB3B')
                    extra_style = ''
                
                quote_id = f"quote_{chunk_id}_{idx}"
                
                if quote and quote.strip():
                    if is_active:
                        content = highlight_quote_in_text(content, quote, color, quote_id)
                        content = content.replace(f'style="background-color: {color}; padding: 2px;"', 
                                                f'style="background-color: {color}; padding: 2px; {extra_style}"')
                    else:
                        content = highlight_quote_in_text(content, quote, color, quote_id)
        
        html_parts.append(f'<div class="chunk-content">{content}</div>')
    
    return ''.join(html_parts)

st.set_page_config(layout="wide", page_title="CRFS Outcome Classification Results")

st.title("CRFS Outcome Classification Results")

if 'selected_outcome' not in st.session_state:
    st.session_state.selected_outcome = None

output_dir = Path("output")
chunks_paths = [
    Path("data/chunks.json"),
    Path("data/chunks1.json"), 
    Path("data/chunks2.json")
]

documents = load_summary_files(output_dir)

if not documents:
    st.error("No summary files found in output directory")
    st.stop()

all_chunks, doc_to_corpus = build_chunks_mapping(chunks_paths)

with st.sidebar:
    st.header("Document Selection")
    
    # Get all unique corpus names
    available_corpora = list(set(doc_to_corpus.values()))
    available_corpora.sort()
    corpus_options = ["All"] + available_corpora
    
    selected_corpus = st.selectbox(
        "Select Corpus",
        options=corpus_options
    )
    
    # Filter documents by selected corpus
    doc_options = {d['document_id']: d for d in documents}
    if selected_corpus != "All":
        filtered_doc_options = {
            doc_id: doc_data for doc_id, doc_data in doc_options.items()
            if doc_to_corpus.get(doc_id) == selected_corpus
        }
    else:
        filtered_doc_options = doc_options
    
    if not filtered_doc_options:
        st.error(f"No documents found for corpus: {selected_corpus}")
        st.stop()
    
    selected_doc_id = st.selectbox(
        "Select Document",
        options=list(filtered_doc_options.keys()),
        format_func=lambda x: x[:80] + "..." if len(x) > 80 else x
    )
    
    selected_doc = filtered_doc_options[selected_doc_id]
    selected_doc_corpus = doc_to_corpus.get(selected_doc_id, "Unknown")
    
    st.divider()
    st.subheader("Summary Statistics")
    
    if selected_corpus == "All":
        st.write(f"**Viewing:** All Corpora ({len(documents)} documents)")
        corpus_counts = {}
        for doc_id in doc_options.keys():
            corpus = doc_to_corpus.get(doc_id, "Unknown")
            corpus_counts[corpus] = corpus_counts.get(corpus, 0) + 1
        
        for corpus, count in sorted(corpus_counts.items()):
            st.write(f"• {corpus}: {count} documents")
    else:
        corpus_doc_count = len(filtered_doc_options)
        st.write(f"**Corpus:** {selected_corpus}")
        st.write(f"**Documents in corpus:** {corpus_doc_count}")
    
    st.write(f"**Current document corpus:** {selected_doc_corpus}")
    
    total_outcomes = sum(len(c.get('final_outcomes', [])) for c in selected_doc['chunks'])
    immediate_count = sum(
        1 for c in selected_doc['chunks'] 
        for o in c.get('final_outcomes', []) 
        if o['outcome_time'] == 'immediate'
    )
    intermediate_count = total_outcomes - immediate_count
    
    st.metric("Total Chunks", selected_doc['total_chunks'])
    st.metric("Total Outcomes", total_outcomes)
    st.metric("Immediate Outcomes", immediate_count)
    st.metric("Intermediate Outcomes", intermediate_count)
    
    st.divider()
    st.subheader("Filters")
    
    time_filter = st.multiselect(
        "Outcome Time",
        ['immediate', 'intermediate'],
        default=['immediate', 'intermediate']
    )

st.header(f"Document: {selected_doc_id[:100]}")
st.subheader(f"Corpus: {selected_doc_corpus}")

col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("Outcomes")
    
    chunks_with_content = []
    for chunk in selected_doc['chunks']:
        chunk_id = chunk['chunk_id']
        if chunk_id in all_chunks:
            chunk['content'] = all_chunks[chunk_id]['content']
        chunks_with_content.append(chunk)
    
    outcomes_by_type = {}
    for chunk in chunks_with_content:
        chunk_id = chunk['chunk_id']
        for idx, outcome in enumerate(chunk.get('final_outcomes', [])):
            outcome_key = f"{outcome['outcome_time']}_{outcome['outcome_type']}"
            
            if outcome_key not in outcomes_by_type:
                outcomes_by_type[outcome_key] = {
                    'outcome_time': outcome['outcome_time'],
                    'outcome_type': outcome['outcome_type'],
                    'instances': []
                }
            
            outcomes_by_type[outcome_key]['instances'].append({
                'chunk_id': chunk_id,
                'outcome_idx': idx,
                'outcome': outcome
            })
    
    sorted_outcomes = sorted(
        outcomes_by_type.items(),
        key=lambda x: (x[1]['outcome_time'], x[1]['outcome_type'])
    )
    
    for outcome_key, outcome_group in sorted_outcomes:
        outcome_time = outcome_group['outcome_time']
        outcome_type = outcome_group['outcome_type']
        instances = outcome_group['instances']
        
        if outcome_time not in time_filter:
            continue
        
        outcome_time_label = outcome_time.title()
        color = OUTCOME_COLORS.get(outcome_type, '#FFEB3B')
        
        button_label = f"[{outcome_time_label}] {outcome_type} ({len(instances)})"
        
        if st.button(
            button_label,
            key=f"outcome_{outcome_key}",
            use_container_width=True
        ):
            st.session_state.selected_outcome = {
                'outcome_type': outcome_type,
                'outcome_time': outcome_time,
                'instances': instances
            }
            st.rerun()
    
    if st.session_state.selected_outcome:
        outcome_data = st.session_state.selected_outcome
        instances = outcome_data.get('instances', [])
        
        st.divider()
        st.subheader(f"Details: {outcome_data['outcome_type']}")
        st.write(f"**{len(instances)} instance(s)**")
        
        for inst_idx, inst in enumerate(instances):
            chunk_id = inst['chunk_id']
            outcome = inst['outcome']
            
            chunk_info = next((c for c in chunks_with_content if c['chunk_id'] == chunk_id), None)
            heading_text = ' > '.join([h['text'] for h in chunk_info.get('heading_path', [])]) if chunk_info else ''
            
            with st.expander(f"Instance {inst_idx + 1}: {heading_text}", expanded=(len(instances) == 1)):
                st.markdown("**Justification:**")
                st.write(outcome.get('justification', ''))
                
                st.markdown("**Quote:**")
                st.info(outcome.get('quote', ''))

with col2:
    st.subheader("Document Text")
    
    outcomes_by_chunk = {}
    for chunk in chunks_with_content:
        outcomes_by_chunk[chunk['chunk_id']] = chunk.get('final_outcomes', [])
    
    selected_instances = []
    if st.session_state.selected_outcome:
        selected_instances = st.session_state.selected_outcome.get('instances', [])
    
    full_html = build_full_document_html(chunks_with_content, outcomes_by_chunk, selected_instances)
    
    st.markdown(
        f'<div style="height: 800px; overflow-y: scroll; border: 1px solid #ccc; padding: 20px;">{full_html}</div>',
        unsafe_allow_html=True
    )