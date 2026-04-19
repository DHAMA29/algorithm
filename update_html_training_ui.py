"""
Update HTML to add standalone training UI
"""

html_file = 'templates/index.html'

# Read current HTML
with open(html_file, 'r', encoding='utf-8') as f:
    content = f.read()

# Check if training UI already exists
if 'btn-train-standalone' in content:
    print("✅ Training UI already exists")
else:
    # Find the Engine Monitoring section and add training UI
    engine_section = '''      function showEngineSection() {
        document.getElementById("tab-nav").style.display = "flex";
        document.getElementById("scanner-section").style.display = "none";'''
    
    # Add training functions
    new_functions = '''      // ════════════════════════════════════════════════════════════════
      // STANDALONE ML TRAINING
      // ════════════════════════════════════════════════════════════════

      async function trainModelStandalone() {
        const btn = document.getElementById("btn-train-standalone");
        const resultEl = document.getElementById("training-result");
        
        if (btn.disabled) return;
        
        btn.disabled = true;
        btn.textContent = "⏳ Training (may take 5+ min)...";
        resultEl.style.display = "none";
        
        try {
          const response = await fetch("http://localhost:5000/api/engine/train-standalone", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              days: 1095,  // 3 years of data
              trials: 3    // 3 training trials
            })
          });
          
          const data = await response.json();
          
          if (data.success) {
            resultEl.innerHTML = `
              <div class="training-success">
                <div style="font-weight:600;margin-bottom:12px">✅ ${data.message}</div>
                <div style="font-size:12px;color:var(--text2)">
                  <div>📊 Training Data: ${data.training_samples} samples (${data.training_period_years.toFixed(1)} years)</div>
                  <div>📈 Accuracy: ${data.model_accuracy}%</div>
                  <div>🎯 AUC-ROC: ${data.model_auc_roc}%</div>
                  <div>🧠 Features: ${data.features_selected} best indicators selected</div>
                  <div style="margin-top:8px;font-style:italic">Top 5: ${data.features.slice(0,5).join(', ')}</div>
                  <div style="margin-top:8px;color:var(--green)">✅ Ready for live predictions!</div>
                </div>
              </div>
            `;
            resultEl.style.display = "block";
          } else {
            throw new Error(data.error || 'Training failed');
          }
        } catch (err) {
          resultEl.innerHTML = `<div style="color:var(--red)">❌ ${err.message}</div>`;
          resultEl.style.display = "block";
        } finally {
          btn.disabled = false;
          btn.textContent = "🎓 Train Advanced Model (3yr data)";
        }
      }

      function showEngineSection() {
        document.getElementById("tab-nav").style.display = "flex";
        document.getElementById("scanner-section").style.display = "none";'''
    
    content = content.replace(engine_section, new_functions)
    
    # Now find where to add the standalone training UI button
    # Look for the engine-section div
    engine_ui = '''    <div id="engine-section" style="display: none; padding: 16px; background: var(--bg2); border-radius: 8px; margin-top: 8px;">'''
    
    if engine_ui in content:
        # Add training UI after engine stats
        training_ui = '''
        <!-- Standalone Training Section -->
        <div style="margin-top: 20px; padding: 16px; background: var(--bg3); border: 1px solid var(--border); border-radius: 8px;">
          <div style="font-weight: 600; margin-bottom: 12px; color: var(--purple);">🧠 Advanced ML Training</div>
          <div style="font-size: 12px; color: var(--text2); margin-bottom: 16px;">
            Train on 3 years of synthetic data. No MEXC connection required! Auto-selects best indicators.
          </div>
          <button id="btn-train-standalone" onclick="trainModelStandalone()" class="btn primary" style="width: 100%; padding: 12px;">
            🎓 Train Advanced Model (3yr data)
          </button>
          <div id="training-result" style="display: none; margin-top: 12px; padding: 12px; background: var(--bg2); border-radius: 6px; border: 1px solid var(--green-border);"></div>
        </div>
        '''
        
        # Find the action buttons section and add after it
        action_buttons_end = '''      </div>\n    </div>'''
        
        # Simple approach: add before closing engine-section
        content = content.replace(
            '    </div>\n  </body>',
            training_ui + '\n    </div>\n  </body>'
        )
    
    # Save updated HTML
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ HTML updated with standalone training UI")

print("✨ Update complete!")
