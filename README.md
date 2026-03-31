<h1>Description</h1>
This script helps you to automate your Amazon Listing Syncing. It probably doesn't have much use if you are just uploading 1-20 products. But if you are at 1000s of listings. This can be a useful tool as it will save you hours trying to manually edit listings on the Amazon front-end UI. <br /><br />
Note: This is syncing for edits and optimization. This means your products should already be in Amazon. 
<br /><br />
\*Don't worry. this doesn't eat tokens. We don't use AI for this. Hopefully future implementations will include AI into it so we can fully automate this. However, for now, we are not using as its explosively expensive. 

<h1>How to use this</h1>
<ul>
<li>1) Update .env file with your API keys. </li>
Retrieve your Amazon APIs from <a href="https://solutionproviderportal.amazon.com/?ref_=devhub_nav_spp&ld=NSGoogle&pageName=US%3ASPDS%3ASPAPI-signin#">Amazon seller developer portal</a>. You need to have a valid credentials. 
You will also need to have Amazon developer account
<li>2) Go into Sync(No AI)/templates. Copy amazon_sync_template_v5.xlsx into NPIs folder and update your product descriptions. (if not available, you can run python script to generate the template)</li>
<li>3) To Sync to your products. Simply run <b>sync.py</b>. Alternatively, you may run sync.bat to turn off your laptop after work. Its what i do as I often run the sync before i end work.</li> 
</ul>