chrome.storage.local.get(["enabled"], (result) => {
    if(!result.enabled) return;

    async function scanNode(node){
        try {
            const response = await fetch("http://127.0.0.1:5000/check_word", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ text: node.nodeValue })
            });
            const data = await response.json();
            if(data.blocked){
                node.nodeValue = node.nodeValue.replace(new RegExp(data.word, 'gi'), 'Abuse Word Detected');
            }
        } catch(err){
            console.error("Flask not reachable:", err);
        }
    }

    function scanAllText(root=document.body){
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null, false);
        let node;
        while(node = walker.nextNode()) scanNode(node);
    }

    // Scan initial page
    scanAllText();

    // Observe dynamically added nodes
    const observer = new MutationObserver(mutations => {
        mutations.forEach(mutation => {
            mutation.addedNodes.forEach(node => {
                if(node.nodeType === Node.TEXT_NODE){
                    scanNode(node);
                } else if(node.nodeType === Node.ELEMENT_NODE){
                    scanAllText(node);

                    // Also check Shadow DOM if exists
                    if(node.shadowRoot){
                        scanAllText(node.shadowRoot);
                        observer.observe(node.shadowRoot, { childList: true, subtree: true });
                    }
                }
            });
        });
    });

    observer.observe(document.body, { childList: true, subtree: true });
});
