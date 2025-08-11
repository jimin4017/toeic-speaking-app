# Generates placeholder PWA icons (192x192, 512x512)
param()
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path icons | Out-Null
Add-Type -AssemblyName System.Drawing
function Make-Icon($size, $path) {
  $bmp = New-Object System.Drawing.Bitmap $size, $size
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $bg = [System.Drawing.ColorTranslator]::FromHtml('#0f172a')
  $g.Clear($bg)
  $green = [System.Drawing.ColorTranslator]::FromHtml('#16a34a')
  $brush = New-Object System.Drawing.SolidBrush $green
  $margin = [int]($size * 0.14)
  $diam = [int]($size * 0.72)
  $g.SmoothingMode = 'AntiAlias'
  $g.FillEllipse($brush, $margin, $margin, $diam, $diam)
  $font = New-Object System.Drawing.Font 'Segoe UI', ([float]($size * 0.42)), ([System.Drawing.FontStyle]::Bold)
  $white = [System.Drawing.Brushes]::White
  $format = New-Object System.Drawing.StringFormat
  $format.Alignment = [System.Drawing.StringAlignment]::Center
  $format.LineAlignment = [System.Drawing.StringAlignment]::Center
  $rect = New-Object System.Drawing.RectangleF 0,0,$size,$size
  $g.DrawString('T', $font, $white, $rect, $format)
  $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
  $g.Dispose(); $bmp.Dispose()
}
Make-Icon 192 'icons/icon-192.png'
Make-Icon 512 'icons/icon-512.png'
Write-Host 'Icons generated under icons/ folder.'





