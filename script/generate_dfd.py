import graphviz

# Inisialisasi Canvas (Kiri ke Kanan, Garis Siku-siku)
dot = graphviz.Digraph('AXI_FIFO_Architecture', format='png')
dot.attr(rankdir='LR', spliens='ortho', nodesep='0.8', ranksep='1.2')
dot.attr('node', shape='box', style='filled', fillcolor='white', fontname='Helvetica', fontsize='10')
dot.attr('edge', fontname='Helvetica', fontsize='9')

# --- 1. EXTERNAL PRODUCER ---
with dot.subgraph(name='cluster_producer') as c:
    c.attr(label='External', style='dashed', color='gray')
    c.node('prod', 'Producer\n(Master)', fillcolor='#dcedc8', shape='rect')

# --- 2. WRITE LOGIC & STATUS ---
with dot.subgraph(name='cluster_write') as c:
    c.attr(label='1.0 Write Control & Status', style='solid', color='black', bgcolor='#e3f2fd')
    c.node('wr_logic', 'Write FSM &\nHandshake Logic', fillcolor='#bbdefb')
    c.node('wr_ptr', 'wr_ptr_reg', fillcolor='#fff9c4')
    c.node('count', 'fifo_count_reg', fillcolor='#fff9c4')

# --- 3. BRAM STORAGE ---
with dot.subgraph(name='cluster_bram') as c:
    c.attr(label='2.0 BRAM Storage', style='solid', color='black', bgcolor='#f3e5f5')
    c.node('bram', 'Dual-Port BRAM\n(Memory Core)', shape='cylinder', fillcolor='#e1bee7', width='1.5')

# --- 4. READ LOGIC & SKID BUFFER ---
with dot.subgraph(name='cluster_read') as c:
    c.attr(label='3.0 Read Control & Skid Buffer', style='solid', color='black', bgcolor='#ffe0b2')
    c.node('rd_ptr', 'rd_ptr_reg', fillcolor='#fff9c4')
    c.node('rd_logic', 'FWFT Butler FSM', fillcolor='#ffccbc')
    c.node('skid_buf', 'Skid Buffer\n(Data & Valid Reg)', fillcolor='#fff9c4')

# --- 5. EXTERNAL CONSUMER ---
with dot.subgraph(name='cluster_consumer') as c:
    c.attr(label='External', style='dashed', color='gray')
    c.node('cons', 'Consumer\n(Slave)', fillcolor='#dcedc8', shape='rect')

# ==========================================
# WIRING / INTERCONNECTIONS
# ==========================================

# Data Bus (Penwidth = 2.0 untuk menandakan kabel tebal N-bit)
dot.edge('prod', 'bram', label='s_axis_tdata', penwidth='2.0', color='blue')
dot.edge('bram', 'skid_buf', label='bram_dout', penwidth='2.0', color='blue')
dot.edge('skid_buf', 'cons', label='m_axis_tdata', penwidth='2.0', color='blue')

# Write Control Routing (Tipis)
dot.edge('prod', 'wr_logic', label='s_axis_tvalid')
dot.edge('wr_logic', 'prod', label='s_axis_tready')
dot.edge('wr_logic', 'wr_ptr', label='wr_handshake (Enable)')
dot.edge('wr_logic', 'count', label='+1')
dot.edge('wr_ptr', 'bram', label='bram_wr_addr')
dot.edge('wr_logic', 'bram', label='bram_wr_en')

# Read Control Routing (Tipis)
dot.edge('rd_logic', 'bram', label='bram_rd_en')
dot.edge('rd_ptr', 'bram', label='bram_rd_addr')
dot.edge('count', 'rd_logic', label='fifo_empty')
dot.edge('cons', 'rd_logic', label='m_axis_tready')
dot.edge('rd_logic', 'skid_buf', label='Update Valid/Data')
dot.edge('skid_buf', 'cons', label='m_axis_tvalid')
dot.edge('rd_logic', 'rd_ptr', label='Enable')
dot.edge('rd_logic', 'count', label='-1')

# Render & Save file
dot.render('AXI_FIFO_DFD_Graphviz', view=True)
print("Diagram berhasil di-generate: AXI_FIFO_DFD_Graphviz.png")