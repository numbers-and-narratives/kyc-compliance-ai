import { useState } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';

const SUGGESTED = [
  "How many high risk customers are there?",
  "Show all unresolved critical AML alerts",
  "Which city has the most high risk customers?",
  "List customers with suspicious transactions"
];

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = async (q = question) => {
    if (!q.trim()) return;
    
    const userMsg = { role: 'user', content: q };
    setMessages(prev => [...prev, userMsg]);
    setQuestion("");
    setLoading(true);

    try {
      const res = await axios.post('http://localhost:8000/chat', { question: q });
      const botMsg = { 
        role: 'bot', 
        content: res.data.answer, 
        sql: res.data.sql_query 
      };
      setMessages(prev => [...prev, botMsg]);
    } catch (error) {
      setMessages(prev => [...prev, { role: 'bot', content: "Error connecting to AI. Is the backend running?" }]);
    }
    setLoading(false);
  };

  return (
    <div style={{maxWidth:800, margin:"0 auto", padding:20, fontFamily:"system-ui, -apple-system, sans-serif"}}>
      <h2 style={{textAlign:"center", color:"#003366"}}>🏦 KYC Compliance AI Assistant</h2>
      <p style={{textAlign:"center", color:"#666", marginTop:-10}}>Powered by Groq Llama 3.3 & PostgreSQL</p>
      
      {/* Chat Window */}
      <div style={{height:450, overflowY:"auto", border:"1px solid #ddd", padding:15, borderRadius:12, marginBottom:15, background:"#fafafa"}}>
        {messages.length === 0 && (
          <div style={{textAlign:"center", color:"#999", marginTop:150}}>
            Ask a question about KYC risks, AML alerts, or customer data...
          </div>
        )}
        
        {messages.map((m, i) => (
          <div key={i} style={{marginBottom:15, textAlign: m.role === 'user' ? 'right' : 'left'}}>
            <div style={{
              display:"inline-block", padding:12, borderRadius:12, maxWidth:"85%", textAlign:"left",
              background: m.role === 'user' ? '#003366' : '#ffffff', 
              color: m.role === 'user' ? 'white' : 'black',
              border: m.role === 'bot' ? '1px solid #e0e0e0' : 'none',
              boxShadow: '0 2px 4px rgba(0,0,0,0.05)'
            }}>
              <ReactMarkdown>{m.content}</ReactMarkdown>
              
              {m.sql && (
                <details style={{marginTop:12, fontSize:12}}>
                  <summary style={{cursor:"pointer", color:"#003366", fontWeight:"bold"}}>🔍 View Generated SQL</summary>
                  <pre style={{
                    background:"#1e1e1e", color:"#d4d4d4", padding:10, borderRadius:6, 
                    overflowX:"auto", marginTop:8, fontSize:11
                  }}>
                    {m.sql}
                  </pre>
                </details>
              )}
            </div>
          </div>
        ))}
        {loading && <div style={{color:"#003366", fontStyle:"italic"}}>🧠 Analyzing database...</div>}
      </div>

      {/* Suggested Questions */}
      <div style={{display:"flex", gap:8, marginBottom:15, flexWrap:"wrap"}}>
        {SUGGESTED.map((q,i) => (
          <button key={i} onClick={() => sendMessage(q)}
            style={{
              fontSize:12, padding:"6px 12px", borderRadius:20, border:"1px solid #003366", 
              background:"white", color:"#003366", cursor:"pointer"
            }}
          >
            {q}
          </button>
        ))}
      </div>

      {/* Input Box */}
      <div style={{display:"flex", gap:10}}>
        <input 
          value={question} 
          onChange={e => setQuestion(e.target.value)} 
          onKeyDown={e => e.key === 'Enter' && sendMessage()}
          placeholder="Ask about KYC risks, AML alerts..." 
          style={{flex:1, padding:12, borderRadius:8, border:"1px solid #ddd", fontSize:14}} 
        />
        <button 
          onClick={() => sendMessage()} 
          disabled={loading}
          style={{
            padding:"12px 24px", background: loading ? "#999" : "#003366", color:"white", 
            border:"none", borderRadius:8, cursor:"pointer", fontWeight:"bold", fontSize:14
          }}
        >
          Send
        </button>
      </div>
    </div>
  );
}

export default App;