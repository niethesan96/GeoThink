"""Visual system for the GeoThink research workspace."""
import gradio as gr

JS = """() => {
  document.addEventListener('click', (event) => {
    if (!event.target.closest('#jump-to-analysis')) return;
    event.preventDefault();
    const workspace = Array.from(document.querySelectorAll('#workspace-tabs [role="tab"]')).find(button => button.textContent.trim() === 'Workspace');
    if (workspace) workspace.click();
    requestAnimationFrame(() => document.getElementById('new-analysis')?.scrollIntoView({behavior:'smooth', block:'start'}));
  });
}"""


def workspace_theme():
    return gr.themes.Base(
        primary_hue=gr.themes.colors.teal,
        secondary_hue=gr.themes.colors.slate,
        neutral_hue=gr.themes.colors.slate,
        font=["Segoe UI", "Arial", "sans-serif"],
        font_mono=["Consolas", "monospace"],
    ).set(
        body_background_fill="#f4f7f5", body_background_fill_dark="#f4f7f5",
        body_text_color="#203b35", body_text_color_dark="#203b35",
        block_background_fill="#ffffff", block_background_fill_dark="#ffffff",
        block_border_color="#dfe7e2", block_border_color_dark="#dfe7e2",
        input_background_fill="#f8faf9", input_background_fill_dark="#f8faf9",
        input_border_color="#d9e3dd", input_border_color_dark="#d9e3dd",
        input_placeholder_color="#7b8c85", input_placeholder_color_dark="#7b8c85",
        button_primary_background_fill="#126a55", button_primary_background_fill_dark="#126a55",
        button_primary_background_fill_hover="#0e5645", button_primary_background_fill_hover_dark="#0e5645",
        button_primary_text_color="#ffffff", button_primary_text_color_dark="#ffffff",
        button_secondary_background_fill="#ffffff", button_secondary_background_fill_dark="#ffffff",
        button_secondary_text_color="#36574b", button_secondary_text_color_dark="#36574b",
        block_radius="12px", input_radius="8px", button_large_radius="9px",
    )


CSS = r"""
html, body { background: #f4f7f5 !important; }
.gradio-container { max-width: 1540px !important; margin: auto !important; padding: 0 28px 24px !important; font-family: 'Segoe UI', Arial, sans-serif !important; color: #203b35 !important; background: #f4f7f5 !important; }
.gradio-container footer { display: none !important; }
#app-header, #workspace-metrics, #map-heading, #run-indicator, #app-footer { border: 0 !important; background: transparent !important; padding: 0 !important; }
.gt-header { display: flex; align-items: center; justify-content: space-between; padding: 24px 0 21px; gap: 20px; }
.gt-brand { display: flex; align-items: center; gap: 12px; }
.gt-mark { width: 40px; height: 40px; display: grid; place-items: center; background: #176b56; border-radius: 12px; box-shadow: 0 4px 10px #126a5514; }
.gt-brand-name { font-size: 24px; font-weight: 720; letter-spacing: -0.9px; color: #163f32; line-height: 1.15; }
.gt-brand-sub { font-size: 12px; color: #6c8075; margin-top: 4px; }
.gt-header-right { display: flex; align-items: center; gap: 18px; font-size: 12px; color: #647b6e; }
.gt-badge { display: inline-flex; align-items: center; gap: 7px; border: 1px solid #dce7df; border-radius: 30px; padding: 7px 12px; background: #fff; white-space: nowrap; }
.gt-dot { width: 6px; height: 6px; border-radius: 50%; background: #2f9870; display: inline-block; }
.gt-new-link { color: #23684f !important; text-decoration: none !important; font-weight: 600; }
#workspace-tabs > .tab-nav { gap: 24px; border-bottom: 1px solid #dbe5df !important; background: transparent !important; margin-bottom: 23px; padding: 0 2px; }
#workspace-tabs > .tab-nav button { color: #718277 !important; font-weight: 600; font-size: 13px; padding: 12px 0 14px !important; border: none !important; background: transparent !important; border-radius: 0 !important; }
#workspace-tabs > .tab-nav button.selected { color: #14654e !important; box-shadow: inset 0 -2px 0 #14654e !important; }
#workspace-tabs > .tabitem { padding: 0 !important; border: 0 !important; background: transparent !important; }
#workspace-row { gap: 24px !important; align-items: flex-start !important; }
#analysis-sidebar { flex-grow: 0 !important; flex-basis: 320px !important; min-width: 290px !important; gap: 16px !important; }
#map-column { min-width: 460px !important; gap: 15px !important; }
.gt-panel { padding: 20px !important; background: #ffffff !important; border: 1px solid #e0e8e2 !important; border-radius: 13px !important; box-shadow: 0 3px 12px #133c2603; gap: 13px !important; }
.gt-panel h3 { font-size: 16px !important; font-weight: 650 !important; letter-spacing: -.3px; margin: 0 0 5px !important; color: #1e4032 !important; }
.gt-panel p { font-size: 12px; line-height: 1.6; color: #748278; margin: 0 !important; }
.gt-panel .block { box-shadow: none !important; }
.gt-panel .styler, .gt-workbench-card .styler { background: transparent !important; }
.gradio-container [data-testid="block-info"] { color: #536e5e !important; font-size: 12px !important; font-weight: 550 !important; }
.gt-kicker { font-size: 10px; color: #7d9183; letter-spacing: 1.4px; font-weight: 700; text-transform: uppercase; margin-bottom: 9px; }
.gradio-container label > span, .gradio-container .block-label { color: #536e5e !important; font-size: 12px !important; font-weight: 550 !important; background: transparent !important; }
.gradio-container textarea, .gradio-container input[type=text], .gradio-container input[type=number] { font-size: 13px !important; line-height: 1.5 !important; color: #244235 !important; }
.gradio-container textarea::placeholder, .gradio-container input::placeholder { color: #8c9b91 !important; }
.gradio-container button { transition: background .15s, box-shadow .15s; }
.gradio-container button:focus-visible, .gradio-container input:focus-visible, .gradio-container textarea:focus-visible { outline: 2px solid #209571 !important; outline-offset: 3px !important; }
#run-analysis { min-height: 45px !important; font-size: 13px !important; font-weight: 650 !important; box-shadow: 0 4px 9px #126a551c; }
.gt-minor-button { min-height: 34px !important; font-size: 12px !important; border: 1px solid #dfe7e1 !important; }
#analysis-sidebar .accordion { border: 1px solid #dfe7e1 !important; background: #fff !important; border-radius: 12px !important; }
#analysis-sidebar .accordion > .label-wrap { font-size: 12px !important; color: #385647 !important; padding: 14px !important; }
#analysis-sidebar .accordion .padded { padding: 15px !important; }
.gt-side-note { font-size: 11px !important; color: #839387 !important; line-height: 1.6; }
.gt-metrics { display: grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 12px; }
.gt-metric { background: #fff; border: 1px solid #e1e8e2; border-radius: 11px; padding: 17px 18px 15px; min-width: 0; }
.gt-metric-label { font-size: 11px; color: #778b7d; margin-bottom: 8px; }
.gt-metric-value { font-size: 25px; font-weight: 650; letter-spacing: -1px; color: #1a4433; line-height: 1.1; }
.gt-metric-value.risk { color: #ca7556; }
.gt-metric-note { font-size: 10px; color: #8b9b8f; margin-top: 8px; }
.gt-map-heading { display: flex; align-items: center; justify-content: space-between; gap: 10px; padding: 2px 1px 0; }
.gt-map-heading h2 { margin: 0; font-size: 19px; letter-spacing: -.5px; font-weight: 650; color: #254734; }
.gt-map-meta { font-size: 11px; color: #829185; margin-top: 6px; }
.gt-ready { font-size: 10px; color: #4d775b; display: flex; align-items: center; gap: 6px; background: #e8f1e9; border-radius: 30px; padding: 6px 10px; white-space: nowrap; }
.gt-run-status { padding: 10px 12px; border: 1px solid #dce9df; border-radius: 8px; color: #5b7a63; background: #f3f8f3; font-size: 11px; line-height: 1.5; }
.gt-run-status.running { color: #927539; background: #fbf7ec; border-color: #e9dfbe; }
.gt-run-status.error { color: #a25750; background: #fcf0ee; border-color: #efdad6; }
#world-map { padding: 0 !important; overflow: hidden; border-radius: 13px !important; border: 1px solid #d5e0d7 !important; background: #dce7df !important; box-shadow: 0 5px 20px #20452b08; }
#world-map iframe { display: block; width: 100%; min-height: 580px; height: min(66vh,740px) !important; border-radius: 12px !important; }
#map-help { padding: 0 2px !important; border: 0 !important; background: transparent !important; }
#map-help p { font-size: 10px; color: #8b998e; line-height: 1.5; margin: 0 !important; }
.gt-detail-tabs { background: #fff !important; border: 1px solid #e1e8e2 !important; border-radius: 12px !important; padding: 0 17px 15px !important; }
.gt-detail-tabs > .tab-nav { border-bottom: 1px solid #e4eae5 !important; gap: 16px; }
.gt-detail-tabs > .tab-nav button { background: transparent !important; color: #748477 !important; font-size: 11px !important; border: 0 !important; border-radius: 0 !important; padding: 13px 0 !important; }
.gt-detail-tabs > .tab-nav button.selected { color: #276a4b !important; box-shadow: inset 0 -2px #27704e; }
.gt-detail-tabs .tabitem { padding: 14px 0 0 !important; border: 0 !important; }
.gt-detail-tabs h3, .gt-detail-tabs h2 { font-size: 15px !important; color: #315240 !important; }
.gt-detail-tabs p, .gt-detail-tabs li { font-size: 12px !important; line-height: 1.6 !important; color: #6d7d71; }
.gt-detail-tabs table { font-size: 12px !important; }
.gt-detail-tabs th { background: #f5f8f5 !important; color: #5b7261 !important; }
.gt-log textarea { background: #142b23 !important; color: #c6dfcd !important; font: 11px/1.7 Consolas, monospace !important; }
.gt-empty { text-align: center; padding: 32px 14px; color: #8b9b8f; font-size: 12px; }
.gt-footer { display: flex; justify-content: space-between; gap: 20px; border-top: 1px solid #e0e7e1; padding-top: 18px; margin-top: 24px; color: #94a194; font-size: 10px; }
.gt-workbench-card { background: #fff !important; border: 1px solid #dfe7e1 !important; border-radius: 12px !important; padding: 22px !important; }
@media(max-width: 1050px) {
  .gradio-container { padding: 0 18px 20px !important; }
  #analysis-sidebar { flex-basis: 280px !important; min-width: 260px !important; }
  #workspace-row { gap: 16px !important; }
  .gt-metric { padding: 14px 12px; }
  .gt-metric-value { font-size: 22px; }
}
@media(max-width: 950px) {
  .gt-header { padding: 17px 0; }
  .gt-brand-name { font-size: 21px; }
  .gt-header-right .gt-badge { display: none; }
  #workspace-tabs > .tab-nav { gap: 20px; margin-bottom: 16px; }
  #workspace-row { flex-direction: column !important; }
  #analysis-sidebar { width: 100% !important; min-width: 0 !important; flex-basis: auto !important; order: 2; }
  #map-column { width: 100% !important; min-width: 0 !important; order: 1; }
  #world-map iframe { min-height: 470px; height: 60vh !important; }
  .gt-metric-value { font-size: 22px; }
}
@media(max-width: 520px) {
  .gradio-container { padding: 0 12px 16px !important; }
  .gt-brand-sub { font-size: 10px; }
  .gt-header-right { gap: 0; }
  .gt-new-link { font-size: 11px; }
  .gt-metrics { grid-template-columns: repeat(2,minmax(0,1fr)); gap: 8px; }
  .gt-metric { padding: 12px; }
  .gt-map-heading h2 { font-size: 17px; }
  .gt-footer { flex-direction: column; gap: 6px; }
}
"""
