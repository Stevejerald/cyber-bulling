const toggleBtn = document.getElementById('toggleBtn');
const statusDiv = document.getElementById('status');

chrome.storage.local.get(["enabled"], (result) => {
    if(result.enabled){
        toggleBtn.textContent = "Disable";
        statusDiv.textContent = "Status: Enabled";
    }
});

toggleBtn.addEventListener("click", () => {
    chrome.storage.local.get(["enabled"], (result) => {
        let enabled = !result.enabled;
        chrome.storage.local.set({enabled: enabled}, () => {
            toggleBtn.textContent = enabled ? "Disable" : "Enable";
            statusDiv.textContent = "Status: " + (enabled ? "Enabled" : "Disabled");
        });
    });
});
