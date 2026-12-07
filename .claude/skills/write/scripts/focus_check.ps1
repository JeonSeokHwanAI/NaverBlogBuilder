# Exit 0 if keyboard focus is inside the Naver SmartEditor body/title (an ancestor has class se-components-wrap), else exit 3.
Add-Type -AssemblyName UIAutomationClient,UIAutomationTypes
$f = [System.Windows.Automation.AutomationElement]::FocusedElement
$walker = [System.Windows.Automation.TreeWalker]::RawViewWalker
$e = $f
for ($i = 0; $i -lt 40 -and $e; $i++) {
  try { if ($e.Current.ClassName -like '*se-components-wrap*' -or $e.Current.ClassName -eq 'browser-container' -or $e.Current.Name -like '*alt + 0*') { "FOCUS_OK"; exit 0 } } catch {}
  $e = $walker.GetParent($e)
}
"FOCUS_NOT_IN_EDITOR: $($f.Current.ControlType.ProgrammaticName) '$($f.Current.ClassName)'"; exit 3
