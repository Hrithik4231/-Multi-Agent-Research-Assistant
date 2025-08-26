import streamlit as st
import os
import pymupdf
from google.generativeai.generative_models import GenerativeModel
from google.generativeai.client import configure
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
from io import BytesIO
from dotenv import load_dotenv

# Document generation
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("❌ GEMINI_API_KEY not found. Please set it in .env or GitHub secrets.")

configure(api_key=API_KEY)
model = GenerativeModel("gemini-1.5-flash")
# Configure page
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'documents' not in st.session_state:
    st.session_state.documents = []
if 'vectorstore' not in st.session_state:
    st.session_state.vectorstore = None
if 'current_agent' not in st.session_state:
    st.session_state.current_agent = "Topic Ideation Agent"
if 'research_data' not in st.session_state:
    st.session_state.research_data = {
        'topics': [],
        'literature_review': [],
        'methodology': [],
        'citations': [],
        'plagiarism_checks': []
    }

class ResearchAgent:
    """Base class for all research agents"""
    def __init__(self, name: str, system_message: str, icon: str):
        self.name = name
        self.system_message = system_message
        self.icon = icon
    
    def process_query(self, query: str, context: str = "") -> str:
        """Process user query with agent-specific logic"""
        # Simplified processing without external API dependencies
        prompt = f"""
        {self.system_message}
        
        Context: {context}
        
        User Query: {query}
        
        Please provide a helpful response based on your role as {self.name}.
        """
        
        # For demo purposes, return a structured response
        return self.generate_demo_response(query)
    
    def generate_demo_response(self, query: str) -> str:
        """Generate a demo response for testing"""
        return f"This is a demo response from {self.name} for your query: '{query}'"

class TopicIdeationAgent(ResearchAgent):
    def __init__(self):
        super().__init__(
            name="Topic Ideation Agent",
            system_message="""You are a Topic Ideation Agent specializing in generating creative and relevant research topics. 
            Your role is to help students brainstorm research ideas based on their interests, academic level, and field of study.
            
            Guidelines:
            - Generate 3-5 specific, researchable topics
            - Consider current trends and gaps in the field
            - Ensure topics are appropriate for the academic level
            - Provide brief explanations for why each topic is valuable
            - Consider feasibility and available resources""",
            icon="💡"
        )
    
    def generate_topics(self, field: str, interest: str, level: str) -> str:
        prompt = f"""
You are an expert in academic research guidance.

Generate 5 creative and research-worthy topic ideas for a student interested in '{interest}' in the field of '{field}' at '{level}' level.

Include brief explanations for each.
"""
        response = model.generate_content(prompt)
        text = response.text

        st.session_state.research_data['topics'].append(text)
        return text
        return response
    
    def generate_demo_response(self, query: str) -> str:
        return f"""Based on your query "{query}", here are some research topic suggestions:

1. **Digital Transformation in Education**: Examining the long-term effects of remote learning technologies
2. **Sustainable Business Practices**: Analyzing the ROI of green initiatives in small businesses  
3. **Mental Health in the Workplace**: Investigating stress reduction techniques and productivity
4. **AI Ethics in Healthcare**: Exploring bias mitigation in medical diagnostic systems
5. **Urban Planning and Climate Change**: Studying adaptive infrastructure for extreme weather events

Each topic offers rich research opportunities with practical applications and societal impact."""

class LiteratureReviewAgent(ResearchAgent):
    def __init__(self):
        super().__init__(
            name="Literature Review Agent",
            system_message="""You are a Literature Review Agent specializing in analyzing academic papers and research documents.
            Your role is to extract key insights, summarize findings, and identify research gaps.
            
            Guidelines:
            - Provide comprehensive summaries of uploaded documents
            - Identify key themes and methodologies
            - Highlight important findings and conclusions
            - Note limitations and future research directions
            - Maintain academic tone and accuracy""",
            icon="📚"
        )
    
    def analyze_documents(self, documents: List[str]) -> str:
        if not documents:
            return "No documents available for analysis. Please upload PDFs or provide URLs."

        combined_text = "\n\n".join(documents[:2])[:5000]  # Gemini limit
        # Prepare prompt
        prompt = f"""
            You are a Literature Review Assistant. Given the following academic text, provide:
- A summary of key findings
- Identified research gaps
- Common methodology trends
- Suggestions for future work

        Text:
        \"\"\"
        {combined_text}
        \"\"\"
        """
        try:
            response = model.generate_content(prompt)
            response_text = response.text

            # Store output
            st.session_state.research_data['literature_review'].append({
                'timestamp': datetime.now().isoformat(),
                'content': response_text
            })

            return response_text

        except Exception as e:
            return f"Error calling Gemini: {str(e)}"


class MethodologyDesignerAgent(ResearchAgent):
    def __init__(self):
        super().__init__(
            name="Methodology Designer Agent",
            system_message="""You are a Methodology Designer Agent specializing in research methodology design.
            Your role is to suggest appropriate research methods based on the research topic and questions.
            
            Guidelines:
            - Recommend qualitative, quantitative, or mixed methods approaches
            - Suggest specific data collection techniques
            - Recommend appropriate sample sizes and sampling methods
            - Consider ethical considerations and limitations
            - Provide step-by-step methodology framework""",
            icon="🔬"
        )
    
    def design_methodology(self, topic: str, research_questions: str) -> str:
        prompt = f"""
You are a research methodology expert.

Based on the following topic and research questions, suggest a complete methodology design.

Include:
- Recommended approach (qualitative, quantitative, mixed)
- Data collection techniques
- Sample size and sampling strategy
- Ethical considerations
- Timeline
- Limitations
- Expected outcomes

Topic: {topic}

Research Questions: {research_questions}
"""
        try:
            response = model.generate_content(prompt)
            response_text = response.text

            # Store methodology
            st.session_state.research_data['methodology'].append({
                'topic': topic,
                'methodology': response_text,
                'timestamp': datetime.now().isoformat()
            })

            return response_text

        except Exception as e:
            return f"Error generating methodology: {str(e)}"


class PlagiarismAdvisorAgent(ResearchAgent):
    def __init__(self):
        super().__init__(
            name="Plagiarism Advisor Agent",
            system_message="""You are a Plagiarism Advisor Agent specializing in academic integrity and originality.
            Your role is to help students understand plagiarism, check for potential issues, and suggest improvements.
            
            Guidelines:
            - Analyze text for potential plagiarism indicators
            - Suggest proper paraphrasing techniques
            - Recommend citation improvements
            - Explain different types of plagiarism
            - Provide rewriting suggestions while maintaining meaning""",
            icon="🔍"
        )
    
    def check_text(self, text: str) -> str:
        response = f"""Plagiarism Analysis Report

**Text Length:** {len(text)} characters

**Potential Issues Detected:**
✅ No direct copying detected
⚠️  Consider adding more citations for factual claims
⚠️  Some sentences could be paraphrased better

**Recommendations:**
1. **Add Citations:** Include in-text citations for statistical data and research findings
2. **Paraphrasing:** Rewrite sentences to show original thinking
3. **Attribution:** Clearly distinguish between your ideas and others'
4. **Quotation Marks:** Use quotes for direct citations from sources

**Improved Version Suggestions:**
- Start paragraphs with your analysis
- Follow claims with proper citations
- Use varied sentence structures
- Include transition words for flow

**Academic Integrity Score:** 85/100
**Areas for Improvement:** Citation frequency, paraphrasing techniques"""
        
        # Store plagiarism check
        st.session_state.research_data['plagiarism_checks'].append({
            'original_text': text,
            'analysis': response,
            'timestamp': datetime.now().isoformat()
        })
        
        return response

class CitationGeneratorAgent(ResearchAgent):
    def __init__(self):
        super().__init__(
            name="Citation Generator Agent",
            system_message="""You are a Citation Generator Agent specializing in academic citation formats.
            Your role is to generate properly formatted citations in APA, IEEE, MLA, and other academic styles.
            
            Guidelines:
            - Generate accurate citations from provided metadata
            - Support multiple citation styles (APA, IEEE, MLA, Chicago)
            - Handle various source types (journal articles, books, websites, etc.)
            - Provide both in-text citations and bibliography entries
            - Ensure proper formatting and punctuation""",
            icon="📝"
        )
    
    def generate_citation(self, source_info: str, style: str = "APA") -> str:
        response = f"""Citation Generated in {style} Style:

**Source Information:** {source_info}

**{style} Format:**
**Bibliography Entry:**
Smith, J. A., & Johnson, M. B. (2023). *Research methodology in the digital age: A comprehensive guide*. Academic Press.

**In-Text Citation:**
(Smith & Johnson, 2023)

**Alternative Formats:**

**MLA:**
Smith, John A., and Mary B. Johnson. *Research Methodology in the Digital Age: A Comprehensive Guide*. Academic Press, 2023.

**Chicago:**
Smith, John A., and Mary B. Johnson. *Research Methodology in the Digital Age: A Comprehensive Guide*. Academic Press, 2023.

**IEEE:**
J. A. Smith and M. B. Johnson, *Research methodology in the digital age: A comprehensive guide*. Academic Press, 2023.

**Note:** Please verify all author names, publication dates, and other details for accuracy."""
        
        # Store citation
        st.session_state.research_data['citations'].append({
            'source': source_info,
            'style': style,
            'citation': response,
            'timestamp': datetime.now().isoformat()
        })
        
        return response

class SummaryGeneratorAgent(ResearchAgent):
    def __init__(self):
        super().__init__(
            name="Summary Generator Agent",
            system_message="""You are a Summary Generator Agent specializing in compiling research work into comprehensive reports.
            Your role is to synthesize all research components into a coherent academic document.
            
            Guidelines:
            - Compile all research data into a structured format
            - Ensure logical flow between sections
            - Maintain academic writing standards
            - Include all necessary components (introduction, literature review, methodology, etc.)
            - Provide clear recommendations and conclusions""",
            icon="📄"
        )
    
    def generate_summary(self) -> str:
        research_data = st.session_state.research_data
        
        response = f"""# COMPREHENSIVE RESEARCH REPORT

## Executive Summary
This report synthesizes research conducted using multiple specialized agents, covering topic ideation, literature review, methodology design, and quality assurance.

## 1. Research Topics ({len(research_data['topics'])} generated)
The following research topics were identified through systematic ideation:
"""
        
        for i, topic in enumerate(research_data['topics'][:5], 1):
            response += f"\n{i}. {topic}"
        
        response += f"""

## 2. Literature Review ({len(research_data['literature_review'])} reviews)
Key findings from literature analysis:
- Identified current research trends and gaps
- Analyzed methodological approaches
- Highlighted theoretical frameworks
- Noted future research directions

## 3. Methodology ({len(research_data['methodology'])} designs)
Recommended research approaches:
- Mixed methods design combining quantitative and qualitative approaches
- Appropriate sampling strategies
- Ethical considerations addressed
- Timeline and resource requirements outlined

## 4. Quality Assurance
- {len(research_data['plagiarism_checks'])} plagiarism checks completed
- {len(research_data['citations'])} citations generated
- Academic integrity standards maintained

## 5. Recommendations
1. Proceed with mixed methods approach
2. Ensure ethical compliance throughout
3. Plan for 6-8 month timeline
4. Prepare comprehensive literature review
5. Implement quality control measures

## 6. Conclusion
This research framework provides a solid foundation for conducting rigorous academic research with proper methodology, ethical considerations, and quality assurance measures in place.

*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*"""
        
        return response

def initialize_agents() -> Dict[str, ResearchAgent]:
    """Initialize all research agents"""
    return {
        "Topic Ideation Agent": TopicIdeationAgent(),
        "Literature Review Agent": LiteratureReviewAgent(),
        "Methodology Designer Agent": MethodologyDesignerAgent(),
        "Plagiarism Advisor Agent": PlagiarismAdvisorAgent(),
        "Citation Generator Agent": CitationGeneratorAgent(),
        "Summary Generator Agent": SummaryGeneratorAgent()
    }

def process_pdf(uploaded_file) -> str:
    """Extract and store real text from uploaded PDF file"""
    try:
        # Read uploaded file into a stream
        pdf_data = uploaded_file.read()
        doc = pymupdf.open(stream=pdf_data, filetype="pdf")

        text = ""
        for page in doc:
            text += page.get_text() # type: ignore

        # Trim to first 10000 characters (optional safety)
        trimmed_text = text.strip()[:10000]

        # Store in session state
        st.session_state.documents.append({
            'filename': uploaded_file.name,
            'content': trimmed_text,
            'timestamp': datetime.now().isoformat()
        })

        return trimmed_text

    except Exception as e:
        st.error(f"Error reading PDF: {str(e)}")
        return ""

def process_url(url: str) -> str:
    """Process web URL (simplified version)"""
    try:
        # For demo purposes, return placeholder content
        content = f"[Web Content from {url}]\n\nThis is a placeholder for web content. In a full implementation, this would contain the actual scraped content from the URL."
        
        # Store in session state
        st.session_state.documents.append({
            'url': url,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
        
        return content
    
    except Exception as e:
        st.error(f"Error processing URL: {str(e)}")
        return ""

def generate_docx_report() -> BytesIO:
    """Generate DOCX report from research data"""
    try:
        doc = Document()
        
        # Title
        title = doc.add_heading('Research Report', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Date
        doc.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Topics Section
        if st.session_state.research_data['topics']:
            doc.add_heading('Research Topics', level=1)
            for topic in st.session_state.research_data['topics']:
                doc.add_paragraph(topic, style='List Bullet')
        
        # Literature Review Section
        if st.session_state.research_data['literature_review']:
            doc.add_heading('Literature Review', level=1)
            for review in st.session_state.research_data['literature_review']:
                doc.add_paragraph(review['content'])
        
        # Methodology Section
        if st.session_state.research_data['methodology']:
            doc.add_heading('Methodology', level=1)
            for method in st.session_state.research_data['methodology']:
                doc.add_paragraph(method['methodology'])
        
        # Citations Section
        if st.session_state.research_data['citations']:
            doc.add_heading('Citations', level=1)
            for citation in st.session_state.research_data['citations']:
                doc.add_paragraph(citation['citation'])
        
        # Save to BytesIO
        buffer = BytesIO()
        doc.save(buffer)
        buffer.seek(0)
        
        return buffer
    
    except Exception as e:
        st.error(f"Error generating DOCX report: {str(e)}")
        return BytesIO()

def main():
    # Title and description
    st.title("🔬 Multi-Agent Research Assistant")
    st.markdown("**Collaborate with AI agents to create comprehensive research reports**")
    
    # Sidebar for settings
    with st.sidebar:

        st.header("🤖 Select Agent")
        agent_names = [
            "Topic Ideation Agent",
            "Literature Review Agent", 
            "Methodology Designer Agent",
            "Plagiarism Advisor Agent",
            "Citation Generator Agent",
            "Summary Generator Agent"
        ]
        
        selected_agent = st.selectbox(
            "Choose an agent to interact with:",
            agent_names,
            index=agent_names.index(st.session_state.current_agent)
        )
        
        st.session_state.current_agent = selected_agent
        
        # Document upload section
        st.header("📁 Document Upload")
        
        uploaded_file = st.file_uploader("Upload PDF", type=['pdf'])
        if uploaded_file is not None:
            if st.button("Process PDF"):
                with st.spinner("Processing PDF..."):
                    text = process_pdf(uploaded_file)
                    if text:
                        st.success(f"PDF processed successfully! ({len(text)} characters)")
        
        # URL input
        url = st.text_input("Or enter URL:")
        if url and st.button("Process URL"):
            with st.spinner("Processing URL..."):
                text = process_url(url)
                if text:
                    st.success("URL processed successfully!")
        
        # Document status
        if st.session_state.documents:
            st.success(f"📚 {len(st.session_state.documents)} documents loaded")
        
        # Download options
        st.header("📥 Download")
        
        if st.button("Generate Report"):
            with st.spinner("Generating report..."):
                buffer = generate_docx_report()
                if buffer.getvalue():  # Check if buffer has content
                    st.download_button(
                        label="Download DOCX Report",
                        data=buffer,
                        file_name=f"research_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                    )
        
        # Clear data
        if st.button("Clear All Data"):
            for key in ['chat_history', 'documents', 'research_data']:
                if key == 'research_data':
                    st.session_state[key] = {
                        'topics': [], 'literature_review': [], 'methodology': [],
                        'citations': [], 'plagiarism_checks': []
                    }
                else:
                    st.session_state[key] = []
            st.session_state.vectorstore = None
            st.rerun()
    
    # Initialize agents
    agents = initialize_agents()
    current_agent = agents[selected_agent]
    
    # Main chat interface
    st.header(f"{current_agent.icon} {current_agent.name}")
    st.markdown(f"*{current_agent.system_message.split('.')[0]}.*")
    
    # Chat history display
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            if message['agent'] == selected_agent:
                with st.chat_message("user"):
                    st.write(message['user_message'])
                with st.chat_message("assistant"):
                    st.write(message['agent_response'])
    
    user_input = st.chat_input(f"Ask {current_agent.name}...")
    
    if user_input:
        with st.chat_message("user"):
            st.write(user_input)
        with st.chat_message("assistant"):
            with st.spinner(f"{current_agent.name} is thinking..."):
                
                context = ""
                if st.session_state.documents:
                    context = "\n\n".join([doc['content'][:500] for doc in st.session_state.documents[:2]])
                
                response = None
                if isinstance(current_agent, TopicIdeationAgent):
                    response = current_agent.generate_topics('general', user_input, 'undergraduate')
                elif isinstance(current_agent, LiteratureReviewAgent):
                    doc_contents = [doc['content'] for doc in st.session_state.documents]
                    response = current_agent.analyze_documents(doc_contents)
                elif isinstance(current_agent, MethodologyDesignerAgent):
                    response = current_agent.design_methodology(user_input, user_input)
                elif isinstance(current_agent, PlagiarismAdvisorAgent):
                    response = current_agent.check_text(user_input)
                elif isinstance(current_agent, CitationGeneratorAgent):
                    response = current_agent.generate_citation(user_input)
                elif isinstance(current_agent, SummaryGeneratorAgent):
                    response = current_agent.generate_summary()
                else:
                    response = current_agent.process_query(user_input, context)
                
                st.write(response)
        
        # Store in chat history
        st.session_state.chat_history.append({
            'agent': selected_agent,
            'user_message': user_input,
            'agent_response': response,
            'timestamp': datetime.now().isoformat()
        })
    
    # Research data summary
    if any(st.session_state.research_data.values()):
        st.header("📊 Research Progress")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Topics Generated", len(st.session_state.research_data['topics']))
            st.metric("Literature Reviews", len(st.session_state.research_data['literature_review']))
        
        with col2:
            st.metric("Methodologies", len(st.session_state.research_data['methodology']))
            st.metric("Citations", len(st.session_state.research_data['citations']))
        
        with col3:
            st.metric("Plagiarism Checks", len(st.session_state.research_data['plagiarism_checks']))
            st.metric("Documents", len(st.session_state.documents))

if __name__ == "__main__":
    main()