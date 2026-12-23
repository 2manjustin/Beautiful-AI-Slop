$ErrorActionPreference = "Continue"
$M = "D:\CornerBoothAI\ComfyUI\models"
$HF = "https://huggingface.co"
$files = @(
  @("$HF/QuantStack/Wan2.2-I2V-A14B-GGUF/resolve/main/HighNoise/Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf", "$M\diffusion_models\Wan2.2-I2V-A14B-HighNoise-Q5_K_M.gguf"),
  @("$HF/QuantStack/Wan2.2-I2V-A14B-GGUF/resolve/main/LowNoise/Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf", "$M\diffusion_models\Wan2.2-I2V-A14B-LowNoise-Q5_K_M.gguf"),
  @("$HF/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors", "$M\text_encoders\umt5_xxl_fp8_e4m3fn_scaled.safetensors"),
  @("$HF/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files/vae/wan_2.1_vae.safetensors", "$M\vae\wan_2.1_vae.safetensors"),
  @("$HF/Kijai/WanVideo_comfy/resolve/main/LoRAs/Wan22_Lightx2v/Wan_2_2_I2V_A14B_HIGH_lightx2v_4step_lora_260412_rank_64_fp16.safetensors", "$M\loras\Wan_2_2_I2V_A14B_HIGH_lightx2v_4step_lora_260412_rank_64_fp16.safetensors"),
  @("$HF/Kijai/WanVideo_comfy/resolve/main/LoRAs/Wan22_Lightx2v/Wan_2_2_I2V_A14B_LOW_lightx2v_4step_lora_260412_rank_64_fp16.safetensors", "$M\loras\Wan_2_2_I2V_A14B_LOW_lightx2v_4step_lora_260412_rank_64_fp16.safetensors"),
  @("$HF/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_I2V_14B_480p_cfg_step_distill_rank128_bf16.safetensors", "$M\loras\lightx2v_I2V_14B_480p_cfg_step_distill_rank128_bf16.safetensors")
)
# small files first
$files = $files | Sort-Object { if ($_[1] -match 'gguf') { 2 } elseif ($_[1] -match 'umt5') { 1 } else { 0 } }
foreach ($f in $files) {
  $url, $dst = $f
  New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
  Write-Output "$(Get-Date -f T) START $dst"
  for ($i = 0; $i -lt 5; $i++) {
    & curl.exe -sS -L --fail -C - --retry 5 --retry-delay 10 -o "$dst.part" $url
    if ($LASTEXITCODE -eq 0) { break }
    Write-Output "  curl exit $LASTEXITCODE, retry $i"
    Start-Sleep 10
  }
  if ($LASTEXITCODE -eq 0) { Move-Item -Force "$dst.part" $dst; Write-Output "$(Get-Date -f T) DONE $dst $((Get-Item $dst).Length)" }
}
Write-Output "ALL DONE"
