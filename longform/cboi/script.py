"""Central Bank of India: the long documentary. Every claim is sourced (see SOURCES at the bottom).

Each scene is (visual, narration). Visual kinds:
  title(text, sub)            chapter title card
  card(head, lines)           heading with up to 5 lines
  stat(big, label, note)      one huge number
  chart(title, labels, values, unit, note)   bar chart (negative bars in red)
  quote(text, source)         a quoted line from a document
  timeline(items)             list of (year, event)
  image(commons_title, caption, credit)      public-domain picture from Wikimedia Commons
"""

TITLE = "The Government Bank That Lost ₹6,430 Crore in One Year"

SCENES = [
    # ------------------------------------------------------------------ cold open
    # Opens on a dated moment (like the reference documentaries), then the stakes, then the question.
    ("stat|₹6,430 crore|lost in one year|by a bank the government owns",
     "In one year, a government bank in India lost six thousand, four hundred and thirty crore rupees. "
     "The regulator locked it in a cage for five years. And the bill? It went to you."),
    ("card|June 2017|The Reserve Bank of India steps in",
     "It started with a letter. In June 2017, the Reserve Bank of India told one of the oldest banks in the country: "
     "stop making big loans, stop paying dividends, stop opening branches. It did not get better. Two years later, "
     "almost one in every five rupees it had lent out had gone bad."),
    ("stat|5 years|under emergency restrictions|June 2017 to September 2022",
     "It would stay under those restrictions for more than five years. Of every government bank caught in the same net, "
     "it was the very last to be let out."),
    ("card|Central Bank of India|Founded 1911 as India's first fully Indian-owned bank|Born out of the freedom movement|Today: about 4,600 branches",
     "And this was not some shady lender in a back room. This was the Central Bank of India, founded in 1911 by a young clerk "
     "who believed Indians should run their own money. So how did a bank born out of the freedom movement end up here? "
     "Frauds, fugitive diamond traders, court cases, a bank the government once wanted to sell. And how much of it was really shady? Hold on to one detail along the way: why its founder wanted a bank Indians could trust in the first place. Because at the very end, that reason comes back."),
    ("card|Sources on screen|RBI orders, court rulings, annual results|Allegations are labelled as allegations",
     "Everything here comes from public records. And where a court cleared someone, we will tell you that too."),
    ("title|Central Bank of India|The Rise, The Fall, and The Scandals",
     "This is how it happened."),

    # ------------------------------------------------------------------ chapter 1: the founding
    ("title|Chapter 1|A Bank for Indians",
     "Chapter one. A bank for Indians."),
    ("card|Bombay, 1880s|Banking in India was run by British-owned banks|Indian traders had few places of their own to save and borrow",
     "To understand why this bank exists, you have to go back to Bombay at the end of the nineteenth century. "
     "Banking in India was dominated by British-owned institutions. Indians deposited money in them, but Indians did not run them."),
    ("card|Sorabji Pochkhanawala|Born 9 August 1881, Bombay|His father died when he was six|The family lost most of its savings in a bank failure",
     "Sorabji Nusserwanji Pochkhanawala was born in Bombay on the ninth of August, 1881. "
     "His father died when he was six years old, and the family lost most of its savings when a bank failed. "
     "So from childhood, he knew exactly what it meant when a bank let people down."),
    ("card|A clerk on ₹20 a month|Joined the Chartered Bank of India, Australia and China|First Indian Certificated Associate of the Institute of Bankers, London",
     "He failed his first university exams and left college. His elder brother got him a job as a clerk at the Chartered Bank of India, Australia and China, "
     "on a salary of twenty rupees a month. He taught himself banking from a journal published by the Institute of Bankers in London, "
     "sat its exams, and became the first Indian to qualify as a Certificated Associate of that institute."),
    ("card|Seeing the ceiling|Racism inside British banks|1905: leaves to join the new Bank of India as accountant",
     "But he kept running into a ceiling. Inside the British banks, Indians were clerks, not decision makers, and he later described the racism he met there. "
     "In 1905, after seven years, he resigned and joined the newly formed Bank of India as its accountant."),
    ("card|The swadeshi idea|Buy Indian, build Indian|Why not bank Indian too?",
     "This was the era of the swadeshi movement: buy Indian goods, build Indian industry. "
     "Pochkhanawala asked a simple question. If Indians should make their own cloth, why shouldn't they run their own banks?"),
    ("card|December 1911|Central Bank of India opens in Bombay|Chairman: Sir Pherozeshah Mehta|Capital: ₹50 lakh in ₹50 shares",
     "With money from a business associate, Kalianji Vardhaman Jetsey, he put together a board of Hindu, Muslim and Parsi merchants. "
     "Sir Pherozeshah Mehta, one of the most famous public figures in Bombay, agreed to be chairman. "
     "In December 1911, the Central Bank of India opened its doors, with a capital of fifty lakh rupees in fifty-rupee shares."),
    ("stat|70+ accounts|opened in the first week|₹1.5 lakh deposited",
     "In its first week, more than seventy accounts were opened, with about one and a half lakh rupees deposited. "
     "It was the first commercial bank in India that was wholly owned and managed by Indians."),
    ("timeline|1921|Home Savings Safe Deposit Scheme|1924|A separate department for women customers|1926|Safe deposit lockers and Rupee Travellers' Cheques|1929|Executor and Trustee Department|1932|Deposit Insurance Benefit Scheme",
     "And it didn't just exist. It innovated. In 1921 it launched a home savings scheme to get ordinary families saving. "
     "In 1924 it opened a separate department just for women customers, at a time when that was almost unheard of. "
     "In 1926 it introduced safe deposit lockers and rupee travellers' cheques. Later came a trustee department and a deposit insurance scheme, "
     "decades before India had a national deposit insurance system."),
    ("card|Growing up fast|1923: takes over the Tata Industrial Bank|1936: helps set up the Central Exchange Bank in London|Branches as far as Rangoon",
     "It grew quickly. In 1923, after the collapse of the Alliance Bank of Simla shook the banking world, it took over the Tata Industrial Bank. "
     "In 1936 it helped create the Central Exchange Bank of India in London, the first Indian exchange bank abroad, which Barclays bought two years later. "
     "Before the Second World War it even had a branch in Rangoon, in Burma, financing trade between Burma and India."),
    ("card|Sir Sorabji|Knighted in 1934 for services to banking|Died 4 July 1937",
     "Pochkhanawala became managing director, was knighted in 1934 for his services to Indian banking, and died in July 1937. "
     "He left behind exactly what he had wanted: a large, Indian-run bank. What happened to it next is where the trouble begins. Because within thirty years, the bank would no longer belong to the people who built it."),

    # ------------------------------------------------------------------ chapter 2: government takes over
    ("title|Chapter 2|The Government Takes Over",
     "Chapter two. The government takes over."),
    ("card|1963: Burma|The Burmese government nationalises the bank's operations there|They become People's Bank No. 1",
     "The first warning that a bank can lose things it does not control came from Burma. In 1963, Burma's military government nationalised the bank's Burmese business. "
     "Overnight it became People's Bank Number One."),
    ("card|19 July 1969|Indira Gandhi's government nationalises 14 major banks|Central Bank of India is one of them",
     "Six years later, it happened at home. On the nineteenth of July, 1969, Prime Minister Indira Gandhi's government nationalised fourteen of India's biggest private banks. "
     "The Central Bank of India was one of them. A bank founded so that Indians would control their own money was now controlled by the Indian government."),
    ("card|Why nationalise?|Push credit to farmers, small business and villages|Stop a few industrial families controlling deposits",
     "The official reasons sounded good: banks had mostly lent to big industrial houses, and the government wanted credit to reach farmers, small businesses and villages. "
     "And in many ways it worked. Branches spread into rural India on a scale private banks had never attempted."),
    ("card|The side effect|Lending decisions could be shaped by politics|Top bosses appointed by the government|Losses eventually covered by taxpayers",
     "But nationalisation also created the problem that runs through the rest of this story. When the government owns a bank, "
     "the government appoints its bosses, can influence who gets loans, and in the end, it is the taxpayer who covers the losses."),
    ("timeline|1976|Merchant Banking Cell|1980|Centralcard, with Visa: one of India's first credit cards|1989|Cent Bank Home Finance, Bhopal|1994|Quick Cheque Collection service",
     "For a while, the bank still led on products. In 1980 it was one of the first banks in India to issue a credit card, in partnership with Visa. "
     "In 1989 it set up a housing finance subsidiary. But at the same time, something was going badly wrong in London. A young trader was about to drag three Indian banks into one of the strangest cases of the decade."),

    # ------------------------------------------------------------------ chapter 3: Sethia
    ("title|Chapter 3|The London Affair",
     "Chapter three. The London affair."),
    ("card|Rajendra Sethia|London-based commodities trader|Built a trading empire in the late 1970s and early 1980s",
     "In the early 1980s, a young Indian commodities trader in London named Rajendra Sethia was being called a billionaire. "
     "His trading company, ESAL Commodities, dealt in sugar and other goods across Africa and beyond."),
    ("card|The banks behind him|London branches of:|Punjab National Bank|Central Bank of India|Union Bank of India",
     "His business ran on credit, and much of that credit came from the London branches of three Indian public sector banks: "
     "Punjab National Bank, Union Bank of India, and the Central Bank of India."),
    ("card|1984: Collapse|ESAL Commodities goes into liquidation|Huge debts left behind|Regulators force all three banks to close their London branches",
     "Then it collapsed. After coups in Nigeria and Sudan wrecked his trade, ESAL went into liquidation in 1984, leaving huge debts. "
     "Managers at the London branches were accused of approving dubious loans, and regulators in Britain and India forced all three banks to shut their London branches."),
    ("card|1 March 1985|CBI arrests Sethia in India|Charges: cheating, forgery, conspiracy with bank staff|He spends time in Tihar Jail",
     "In March 1985, India's Central Bureau of Investigation arrested Sethia. He was charged with defrauding the banks and conspiring with bank employees at those London branches, "
     "and he spent time in Delhi's Tihar Jail."),
    ("card|August 2019: Acquitted|After 34 years, a Delhi court acquits him of all charges|The court said the CBI produced no witness and no incriminating evidence",
     "Here is the twist. The case dragged on for thirty-four years. In August 2019, a Delhi court acquitted Sethia of all charges, "
     "saying the CBI had not produced a single witness or any incriminating evidence in all that time. "
     "Sethia himself has claimed the case was political. That is his claim, and it has not been proven. "
     "What is a matter of record is that an Indian bank lost its London presence, and the criminal case behind it went nowhere for three and a half decades. But London was a warm-up. The real damage was still twenty years away, and it would be measured in thousands of crores."),

    # ------------------------------------------------------------------ chapter 4: the bad loan bomb
    ("title|Chapter 4|The Bad Loan Bomb",
     "Chapter four. The bad loan bomb."),
    ("card|2008 to 2014|Banks lend heavily to power, steel, roads and telecom|Many projects stall|Loans quietly go bad",
     "Fast forward to the boom years after 2008. Indian public sector banks lent huge sums to power plants, steel mills, roads, and telecom companies. "
     "Many of those projects stalled. Some borrowers struggled honestly. Others, investigators would later allege, moved the money somewhere else entirely."),
    ("card|2009|Central Bank of India is one of 12 public sector banks given fresh government capital",
     "Even in 2009, the government had to put fresh capital into the bank, as one of twelve public sector banks recapitalised that year. "
     "But the real storm was still coming."),
    ("card|The Asset Quality Review|2015: RBI forces banks to stop hiding bad loans|Loans that were 'restructured' had to be called what they were",
     "In 2015, the Reserve Bank of India ran what it called an Asset Quality Review. It told banks to stop dressing up failing loans as restructured, "
     "and to recognise them as bad. Across the system, the hidden damage came pouring out."),
    ("chart|Central Bank of India: net profit (₹ crore)|FY15,FY16,FY17,FY18,FY19,FY20,FY21,FY22,FY23,FY24,FY25,FY26|606,-1418,-2439,-5105,-5641,-1121,-888,1045,1582,2549,3785,4369|₹ crore|Standalone, as reported. Source: company results via Screener",
     "Look at this chart. In financial year 2015, the bank made a profit of about six hundred crore rupees. "
     "The next year it lost over fourteen hundred crore. Then over two thousand four hundred crore. Then over five thousand one hundred crore. "
     "Then five thousand six hundred and forty crore. Six years of losses in a row."),
    ("stat|21.48%|gross bad loans, March 2018|Then 19.29% in March 2019",
     "At the worst point, in March 2018, more than twenty one percent of everything the bank had lent was classified as non-performing. "
     "A year later it was still above nineteen percent. For comparison, a healthy bank usually keeps this figure in the low single digits."),
    ("card|The RBI's 'divergence' finding|The bank reported net bad loans of ₹11,333 crore|RBI's own assessment: ₹13,898 crore|A gap of ₹2,565 crore",
     "And here is where it gets uncomfortable. For financial year 2019, the bank reported net bad loans of about eleven thousand three hundred crore rupees. "
     "When the RBI did its own inspection, it said the real figure was about thirteen thousand nine hundred crore. "
     "A gap of more than two and a half thousand crore. In banking language, this is called divergence."),
    ("stat|₹5,641 cr → ₹6,430 cr|FY19 loss, before and after the RBI's review|Disclosed November 2019",
     "Once the RBI's numbers were applied, the bank's loss for that year went from five thousand six hundred and forty one crore rupees "
     "to six thousand four hundred and thirty crore. It had already found divergence in the year before as well. "
     "Underreporting bad loans is not automatically fraud. Banks and regulators can honestly disagree. But when it happens two years running, "
     "people are entitled to ask how much they were being told. And the regulator was about to step in."),

    # ------------------------------------------------------------------ chapter 5: PCA
    ("title|Chapter 5|Five Years on a Leash",
     "Chapter five. Five years on a leash."),
    ("card|June 2017: Prompt Corrective Action|Triggered by: high net bad loans and negative return on assets|Net NPA in March 2017: 10.20%",
     "In June 2017, the RBI placed the Central Bank of India under its Prompt Corrective Action framework. "
     "The triggers were high net bad loans, over ten percent, and a negative return on assets. In plain words, the bank was losing money on what it owned."),
    ("card|What PCA means|Limits on big new loans|No dividends|Curbs on expenses and expansion|Closer RBI monitoring",
     "Prompt Corrective Action is the regulator's emergency brake. A bank under it faces limits on large new loans, cannot pay dividends, "
     "has its spending and expansion restricted, and is watched far more closely. It is designed to stop a weak bank from digging itself deeper."),
    ("card|The taxpayer steps in|Sept 2018: ₹2,350 crore via recapitalisation bonds|March 2021: part of ₹14,500 crore for four weak banks|Zero-coupon bonds, which ratings agencies questioned",
     "And who paid to keep it alive? The government, which means taxpayers. In September 2018, the government put in two thousand three hundred and fifty crore rupees "
     "through recapitalisation bonds. In March 2021, it was one of four weak banks sharing fourteen thousand five hundred crore. "
     "Those later bonds paid no interest at all, and rating agencies questioned how much real capital they actually created."),
    ("card|Other banks escape|Many weak public banks were merged into stronger ones|IOB and UCO Bank exit PCA in September 2021|Central Bank is left alone",
     "While this was happening, many other weak public sector banks were merged into bigger ones and their problems disappeared from view. "
     "Indian Overseas Bank and UCO Bank got out of PCA in September 2021. The Central Bank of India was left as the last one standing."),
    ("card|20 September 2022|RBI lifts PCA restrictions|Net NPA down to 3.93%|Capital ratio up to 13.33%|'Subject to certain conditions and continuous monitoring'",
     "Finally, on the twentieth of September, 2022, the RBI lifted the restrictions. Net bad loans had come down to under four percent, and the capital ratio had risen above thirteen percent. "
     "But even then, the RBI said the bank remained subject to certain conditions and continuous monitoring, and the bank had to commit in writing to keep meeting the rules. So the bank survived. But that still leaves the obvious question: who borrowed all that money, and why didn't they pay it back?"),

    # ------------------------------------------------------------------ chapter 6: who didn't pay
    ("title|Chapter 6|Who Didn't Pay It Back",
     "Chapter six. Who didn't pay it back."),
    ("stat|₹1.44 lakh crore|in loan defaults the bank is chasing|4,903 recovery cases filed, as of January 2026",
     "So where did the money go? According to a report in The Pioneer in 2026, the Central Bank of India is chasing loan defaults of about one point four four lakh crore rupees, "
     "and had filed four thousand nine hundred and three recovery cases against defaulters by January 2026."),
    ("chart|Largest dues named in the report (₹ crore)|Videocon,RCom group,Dunn Foods,Punj Lloyd,Coastal Energen,Lanco,Rolta,S Kumars,Gitanjali|25299,4402,4191,4055,3630,3543,3422,3146,2815|₹ crore|As reported by The Pioneer, 2026. Many are in insolvency; amounts are dues, not proven fraud",
     "The names on that list read like a who's who of Indian corporate collapses. The Videocon group, with about twenty five thousand crore. "
     "Anil Ambani's Reliance Communications group companies, about four thousand four hundred crore. Punj Lloyd, Lanco Infratech, Rolta India, S Kumars. "
     "An important point: being on this list means a company owes money and has defaulted. Many are in insolvency proceedings. It does not by itself mean fraud."),
    ("card|The diamond connection|Gitanjali Gems: ₹2,815 crore (Mehul Choksi)|Winsome Diamonds: about ₹1,400 crore (Jatin Mehta)|Forever Precious Diamonds: ₹1,267 crore",
     "But some names do carry a darker history. Gitanjali Gems, linked to Mehul Choksi, the fugitive at the centre of the Punjab National Bank scam, owes about two thousand eight hundred crore. "
     "Winsome Diamonds, linked to the diamond trader Jatin Mehta, about fourteen hundred crore. "
     "These are businesses whose promoters left India while banks were left holding the losses."),
    ("card|December 2025: Reliance Telecom|Central Bank classifies the loan accounts of Reliance Telecom (an RCom subsidiary) as fraud|RCom says it relates to the period before insolvency",
     "In December 2025, Reliance Communications told the stock exchanges that the Central Bank of India had classified the loan accounts of its subsidiary, Reliance Telecom, as fraud. "
     "RCom said the transactions related to the period before the company entered insolvency, and that the resolution plan would decide how they are handled. Defaults are one thing. But some of these loans ended up in front of judges. And one of them would put the bank's own former chairman in a CBI charge-sheet."),

    # ------------------------------------------------------------------ chapter 7: the cases
    ("title|Chapter 7|The Cases",
     "Chapter seven. The cases. Now let's look at specific criminal cases connected to the bank, and, importantly, how each one actually ended."),
    ("card|Case 1: Chennai, 1996|Nungambakkam branch|Loans to Sujatha Films and G.V. Films|Forged documents, more than ₹10.19 crore lost",
     "Case one. Chennai. In October 1996, the bank's own Nungambakkam branch complained to the CBI. Loans had been given to two film companies, "
     "Sujatha Films and G.V. Films, using forged documents, with officials allegedly abusing their positions. The loss to the bank was more than ten crore rupees."),
    ("card|Verdict: August 2025|Two former branch managers: 9 years rigorous imprisonment each|A private person: 6 years|G.V. Films Ltd fined",
     "The verdict came in August 2025, almost twenty nine years later. Two former branch managers, T.R. Venkatraman and P. Swaminathan, were each sentenced to nine years of rigorous imprisonment. "
     "A private person got six years, and the company was fined. Four other accused, including the main accused and three bank officials, had died before the verdict, so the charges against them lapsed."),
    ("quote|Bank officials 'abused their official positions' causing 'wrongful loss to the bank'|CBI, on the Chennai case conviction, 2025",
     "This one is not an allegation anymore. It is a conviction. Bank managers, inside the bank, helped cause a loss to the bank. "
     "But notice the timeline. Twenty nine years from complaint to verdict, and four of the accused never faced judgement at all."),
    ("card|Case 2: Electrotherm, 2010-11|Loans for a steel plant in Tanzania|Export packing credit of ₹330 crore, ₹247.5 crore disbursed|CBI alleges the money was diverted to other banks and builders",
     "Case two. Electrotherm India. In 2010 and 2011, the bank gave this company loan facilities to build a steel plant in Tanzania. "
     "The CBI alleged that two hundred and forty seven and a half crore rupees, given as export credit for raw materials, was instead moved to the company's accounts at other banks and to builders. "
     "The total alleged scam was put at about four hundred and thirty seven crore rupees."),
    ("card|The ex-chairman is charged|2014: CBI charge-sheets seven people|Including the bank's former Chairman and MD, S. Sridhar",
     "In 2014, the CBI charge-sheeted seven people, including the bank's own former Chairman and Managing Director, Srinivas Sridhar. "
     "The allegation was that the loan proposal was pushed through at unusual speed."),
    ("quote|'Mere suspicion against him is not enough to frame a charge'|Supreme Court of India, October 2024",
     "But the courts disagreed. The Gujarat High Court discharged him, and in October 2024 the Supreme Court dismissed the CBI's challenge. "
     "The judges said there was no material showing he had any role in sanctioning the loan, that fast processing alone is not a crime, and that mere suspicion is not enough. "
     "So the former chairman is cleared. The question of where that money went is a separate one."),
    ("card|Case 3: S Kumars Nationwide|April 2022: CBI books the textile company and 14 others|Alleged loss to a bank consortium: ₹1,245 crore|Funds allegedly diverted 2012-2018",
     "Case three. In April 2022, the CBI booked the textile company S Kumars Nationwide and fourteen others, including its promoters and directors, "
     "for an alleged fraud of about one thousand two hundred and forty five crore rupees on a consortium led by IDBI Bank. "
     "The Central Bank of India was one of the lenders. Funds were allegedly misused between 2012 and 2018. This case is about the borrower, not bank staff."),
    ("card|Case 4: HDIL|Loan of ₹346.62 crore from Central Bank of India|Bank alleges a loss of ₹57.58 crore|Accused: HDIL and the Wadhawans",
     "Case four. HDIL, the real estate company of Rakesh and Sarang Wadhawan, the same family at the centre of the PMC Bank collapse. "
     "It borrowed three hundred and forty six crore rupees from the Central Bank of India, and the bank alleged a wrongful loss of about fifty eight crore."),
    ("card|September 2026|CBI finds 'no evidence' of bank officials' complicity|Corruption charges dropped|Cheating case against HDIL continues",
     "In September 2026, the CBI told a special court it had found no evidence that any bank official was involved, and the corruption charges were dropped. "
     "The cheating case against HDIL and the Wadhawans continues in a magistrate's court."),
    ("card|The pattern|Bank officials convicted: Chennai case|Ex-chairman: discharged|HDIL: no bank officials' role found|Borrowers: cases still running",
     "So what's the pattern? In the cases we looked at, bank staff were convicted in one old case. In the others, the bank's people were cleared, "
     "and the borrowers are the ones accused. That is a less dramatic story than 'the bank is a criminal organisation'. "
     "But it raises a different question: how did so many bad borrowers get so much money in the first place? And while the courts moved slowly, the regulator kept finding problems of its own."),

    # ------------------------------------------------------------------ chapter 8: the regulator's fines
    ("title|Chapter 8|What the Regulator Found",
     "Chapter eight. What the regulator found. The Reserve Bank of India has fined the Central Bank of India several times in recent years. "
     "These are not allegations. They are official findings, and they tell you how the bank treated its own customers."),
    ("card|November 2020: ₹50 lakh|Broke RBI rules on housing loans paid out upfront to builders|Found during an off-site check of home loans",
     "November 2020. Fifty lakh rupees. For breaking RBI rules on housing loans paid out upfront, rules meant to protect home buyers from builders taking their money before construction."),
    ("card|April 2022: ₹36 lakh|Customers reported unauthorised electronic transactions|Bank failed to credit the disputed money within 10 working days",
     "April 2022. Thirty six lakh rupees. When customers reported fraudulent electronic transactions on their accounts, the RBI's rules say the money must be credited back, temporarily, within ten working days. "
     "The bank did not do that."),
    ("card|May 2023: ₹84.5 lakh|Did not report fraud accounts to RBI within 7 days|Charged customers a flat SMS alert fee instead of actual usage",
     "May 2023. Eighty four and a half lakh rupees. Two failures. It did not report certain accounts as fraud to the RBI within the required seven days after lenders decided they were frauds. "
     "And it charged customers a flat fee for SMS alerts, instead of charging based on actual use."),
    ("card|June 2024: ₹1.455 crore|Lent against subsidies a corporation expected from the government|Again failed to refund disputed fraud amounts in 10 days|Failed to settle complaints within 90 days",
     "June 2024. One crore, forty five and a half lakh rupees, its biggest fine in this list. It gave a loan to a corporation secured only against subsidies the corporation was expecting from the government, "
     "which RBI rules restrict. And once again, it failed to refund customers hit by unauthorised electronic transactions within ten days, "
     "and failed to resolve their complaints and pay compensation within ninety days."),
    ("card|March 2026: ₹63.6 lakh|Did not upload customers' KYC records to the central registry on time|Opened extra basic savings accounts for customers who already had one",
     "March 2026. Sixty three point six lakh rupees. It did not upload customers' KYC records to the central registry on time, "
     "and opened extra basic savings accounts for people who already had one, which the rules do not allow."),
    ("stat|≈ ₹3.8 crore|in RBI fines across these five orders|2020 to 2026",
     "Add those five orders together and it comes to about three point eight crore rupees in fines. "
     "For a bank this size, that is small money. What matters more is the pattern: the same failure, not refunding fraud victims on time, appears twice, two years apart. Then the government made an announcement that put the bank's very future in doubt."),

    # ------------------------------------------------------------------ chapter 9: staff and sale
    ("title|Chapter 9|For Sale, and At War With Its Staff",
     "Chapter nine. For sale, and at war with its own staff."),
    ("card|February 2021: the Budget|Government announces it will privatise two public sector banks|June 2021: NITI Aayog recommends Central Bank of India and Indian Overseas Bank",
     "In the February 2021 Budget, Finance Minister Nirmala Sitharaman announced that the government would privatise two public sector banks. "
     "In June 2021, reports said the government's think tank, NITI Aayog, had recommended the Central Bank of India and Indian Overseas Bank. "
     "The bank Pochkhanawala built for Indians was now a candidate for sale."),
    ("card|What happened next?|Shares jumped about 20% on the news|The sale has not happened|The government still owned 81.19% in June 2026",
     "The shares jumped about twenty percent on the news. And then, nothing. The privatisation never happened. As of June 2026, the government still owned over eighty one percent of the bank."),
    ("card|May 2022: 600 branches?|Reuters reports a plan to shut or merge about 600 branches, 13% of the network|The bank says there is 'no decision as of now' to close a large number",
     "In May 2022, Reuters reported that the bank planned to shut or merge about six hundred loss-making branches, around thirteen percent of its network, to get out of PCA. "
     "The bank publicly said there was no decision as of now to close a large number of branches. Unions did not believe it."),
    ("card|The transfer fight|April 2022: about 3,300 clerical staff transferred|Unions call it a breach of their settlement|Strikes in May and September 2022",
     "Around the same time, about three thousand three hundred clerical employees were transferred, many far from home. "
     "The All India Bank Employees Association said this broke a signed settlement that limited such transfers, and called it vindictive. "
     "Staff went on strike in May 2022 and again for two days in September 2022."),
    ("card|972 appeals|About 250 from women employees|Unions say a May 2022 agreement to re-transfer them was not honoured",
     "Nine hundred and seventy two employees appealed, around two hundred and fifty of them women. The unions said management agreed in May 2022 to fix the transfers, "
     "and then did not. Management's side of that dispute was not reported in detail. But a bank fighting its own staff while trying to escape regulatory restrictions is not a sign of a healthy institution. So after all of this, did the bank actually recover? The numbers say yes. Look closer, and the answer gets complicated."),

    # ------------------------------------------------------------------ chapter 10: today
    ("title|Chapter 10|The Comeback?",
     "Chapter ten. The comeback?"),
    ("card|The numbers look better|Profit every year since FY22|FY26 net profit: ₹4,369 crore|Gross NPA down to 2.39% (Sept 2026)",
     "Here's the part most angry videos leave out. Today, on paper, the bank looks far healthier. It has made a profit every year since 2022, "
     "four thousand three hundred and sixty nine crore rupees in financial year 2026. Its gross bad loan ratio fell to about two point four percent by September 2026."),
    ("card|But look closer|Share price about ₹34, below its book value of about ₹45|10-year share price return: about -9% a year|Taxpayers still own 81%",
     "But look closer. The share price is around thirty four rupees, below the bank's book value, which tells you investors still do not fully trust it. "
     "Over ten years, the share price has fallen around nine percent a year. And taxpayers still own most of it."),
    ("card|Is it 'shady'?|Bank staff convicted in at least one case|Billions lent to borrowers who later defaulted or allegedly diverted funds|Bad loans under-reported two years running|Repeated RBI fines",
     "So, is the Central Bank of India shady? Here's what the record shows. Bank managers were convicted for helping cause a loss in at least one case. "
     "Enormous sums went to borrowers who defaulted, and in some cases are accused of diverting the money. The RBI found bad loans were under-reported two years running. "
     "And the regulator has fined it repeatedly, including for failing customers who were victims of fraud."),
    ("card|And the other side|Ex-chairman cleared by the Supreme Court|No bank officials' role found in the HDIL case|Sethia acquitted after 34 years|Recovered from 6 years of losses",
     "And on the other side: its former chairman was cleared by the Supreme Court. Investigators found no role for bank officials in the HDIL case. "
     "The man at the centre of the London scandal was acquitted. And the bank did crawl back from six straight years of losses."),
    ("card|The real story|Weak lending decisions|Slow, toothless prosecutions|Political ownership|Taxpayers paying for it",
     "Maybe the honest answer is that the biggest problem isn't one villain. It's a system. Loans that should never have been given. "
     "Criminal cases that take thirty years. A bank owned by the government, run by government appointees, and rescued with public money whenever it fails. "
     "Sorabji Pochkhanawala founded this bank because his family lost their savings when a bank failed. A century later, the people paying for this bank's failures were, once again, ordinary Indians. He built it so that a failing bank would never again wipe out a family like his. A hundred years on, the question is simple. Who is this bank really protecting?"),
    ("card|Sources|RBI press releases (2020-2026)|Supreme Court and CBI court reports|Business Standard, Reuters, The Pioneer, PTI|Company results and Wikipedia|Full list in the description",
     "All the sources for this video are listed in the description. If we got something wrong, tell us in the comments and we will correct it. "
     "And if you want more stories about how money really works in India, subscribe to FinanceHubW."),
]

SOURCES = [
    "Central Bank of India, history: https://centralbank.bank.in/en/about-us/profile",
    "Wikipedia, Central Bank of India: https://en.wikipedia.org/wiki/Central_Bank_of_India",
    "Wikipedia, Sorabji Pochkhanawala: https://en.wikipedia.org/wiki/Sorabji_Pochkhanawala",
    "Newslaundry, Rajendra Sethia interview (2019): https://www.newslaundry.com/2019/10/01/rajendra-sethia-interview",
    "Business Standard, Q4 FY19 loss and NPA ratios: https://www.business-standard.com/amp/article/pti-stories/central-bank-of-india-q4-loss-widens-to-rs-2-477cr-on-high-provisioning-119051501354_1.html",
    "Business Standard, FY19 loss after NPA divergence: https://business-standard.com/amp/article/pti-stories/central-bank-of-india-reports-higher-rs-6-430cr-loss-for-fy19-due-to-npa-divergence-119111901428_1.html",
    "Screener, annual net profit: https://www.screener.in/company/CENTRALBK/",
    "Business Standard, RBI removes bank from PCA (2022): https://www.business-standard.com/amp/article/finance/rbi-takes-central-bank-of-india-out-of-pca-framework-122092001068_1.html",
    "Business Standard, Rs 2,350 crore recapitalisation (2018): https://www.business-standard.com/amp/article/finance/psb-recapitalisation-govt-to-inject-rs-23-5-bn-into-central-bank-of-india-118092000016_1.html",
    "Business Standard, Rs 14,500 crore zero-coupon bonds (2021): https://www.business-standard.com/amp/article/finance/govt-to-infuse-rs-14-500-crore-in-4-banks-issue-recapitalisation-bonds-121033100308_1.html",
    "The Pioneer via Kotak Neo, Rs 1.44 lakh crore defaults (2026): https://www.kotakneo.com/news/market-news/central-bank-india-bad-loans-recovery-cases-psu-banks/",
    "Angel One, Reliance Telecom accounts classified as fraud (2025): https://www.angelone.in/news/stocks/central-bank-of-india-declares-rcom-subsidiary-reliance-telecom-loan-accounts-as-fraud",
    "Prokerala/IANS, Chennai CBI court conviction (2025): https://www.prokerala.com/news/articles/a1668298.html",
    "ETV Bharat, Supreme Court on ex-CMD S. Sridhar (2024): https://www.etvbharat.com/en/!bharat/sc-rejects-cbi-plea-challenging-discharge-of-central-bank-of-indias-ex-cmd-in-loan-fraud-case-enn24101606637",
    "Business Standard/PTI, S Kumars Rs 1,245 crore case (2022): https://www.business-standard.com/amp/article/companies/cbi-books-textile-major-s-kumars-in-rs-1-245-crore-loan-fraud-case-122041301070_1.html",
    "Free Press Journal, HDIL case (2026): https://www.freepressjournal.in/mumbai/mumbai-cbi-finds-no-bank-officials-role-in-5758-crore-hdil-loan-fraud-case",
    "RBI penalty, Nov 2020: https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=50645",
    "RBI penalty, Apr 2022: https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=53603",
    "RBI penalty, May 2023: https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=55742",
    "RBI penalty, Jun 2024: https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=58104",
    "RBI penalty, Mar 2026: https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=62453",
    "Business Today, NITI Aayog privatisation recommendation (2021): https://www.businesstoday.in/latest/economy-politics/story/niti-aayog-recommends-privatisation-of-central-bank-indian-overseas-bank-297891-2021-06-07",
    "Business Recorder/Reuters, 600 branches report (2022): https://www.brecorder.com/news/amp/40171453",
    "The Statesman, staff strike over transfers (2022): https://www.thestatesman.com/business/central-bank-of-india-staff-on-strike-protesting-against-vindictive-mass-transfers-1503112793.html",
    "National Herald, AIBEA strike call (2022): https://www.nationalheraldindia.com/amp/story/india/600-branches-closed-down-central-bank-of-india-employees-to-go-on-two-day-strike-on-may-30-31",
]

# One background scene per SCENES entry (same order). No real people's faces: silhouettes, places and objects.
STYLE = ("cinematic stylized 3D render, documentary film still, dramatic volumetric lighting, muted teal and warm "
         "amber colour grade, shallow depth of field, highly detailed, no text, no letters, no logos")
ART = [
    "a towering stack of Indian rupee banknotes collapsing in a dark marble bank hall, dust in light beams",
    "a vast archive room of loan files, one in five folders glowing red, dark atmosphere",
    "a heavy iron chain and padlock wrapped around the front doors of an Indian bank at night",
    "grand Indo-Saracenic bank headquarters in Mumbai at dusk, rain on the street, warm windows",
    "an investigator's desk with stacked court documents, magnifying glass and a desk lamp, dark room",
    "a dramatic low-angle view of an old colonial bank facade with a single beam of light, night fog",
    "Bombay harbour in 1900, sailing ships and colonial buildings, golden sunrise haze",
    "colonial era British bank interior in Bombay 1890s, Indian clerks at wooden desks, British managers on a balcony, silhouettes",
    "a small Bombay home in the 1880s, a grieving family silhouetted at a window, an empty money tin on the table",
    "a young Indian clerk silhouette studying banking books by oil lamp late at night, 1900s office",
    "a lone Indian clerk silhouette at a ledger desk while British officers walk past, cold blue light",
    "swadeshi movement 1905, handloom spinning wheel in front of a crowd of silhouettes holding cloth, warm light",
    "opening day of a new Indian bank in Bombay 1911, merchants in traditional dress entering a stone building, flags",
    "an old wooden bank counter with brass scales, ledger and coins, first deposits, warm lamp light",
    "a 1920s Indian bank hall with a women-only counter, safe deposit lockers wall, sepia tones",
    "a vintage map of British India, Burma and London linked by glowing trade routes, ships and banknotes",
    "a memorial portrait frame in an empty bank boardroom, 1937, candles and soft light",
    "a dramatic 1960s Indian parliament building at night with searchlights, newspapers flying",
    "a 1960s Rangoon colonial bank street with military trucks parked outside, tense mood",
    "a 1969 Indian radio and newspaper on a table announcing news, crowd silhouettes outside a bank",
    "an Indian village with a small new bank branch, farmers with bullock carts queueing, sunrise",
    "a politician silhouette's hand stamping loan approval papers in a smoky government office",
    "a 1980s Indian bank with a vintage credit card machine and a credit card on the counter, neon glow",
    "London 1980s financial district at night, red double decker bus, rain and neon reflections",
    "a silhouette of a young trader in a 1980s London office with telex machines and commodity charts",
    "three Indian bank branch signs on a London street, all in shadow, foggy night",
    "an empty commodity trading floor with papers on the floor, collapse, flickering lights",
    "an Indian prison gate at dawn, Tihar style high walls, a lone silhouette walking in",
    "an old courtroom with towering stacks of dusty case files reaching the ceiling, gavel on desk",
    "a dramatic dark chasm opening in a marble bank floor with banknotes falling in",
    "giant unfinished power plant and steel mill under stormy sky, cranes idle, abandoned",
    "a government vault truck delivering crates of money to a bank at night, spotlight",
    "a regulator inspector silhouette shining a torch into a dark warehouse full of hidden boxes",
    "a dark analytics room with a huge glowing screen, red and amber light on the walls",
    "a storm over a bank building, lightning, red warning lights",
    "an accountant's ledger with two different totals, red ink, magnifying glass, dramatic close-up",
    "a balance scale tipping heavily, coins spilling off, dark background",
    "a giant red emergency brake lever inside a bank control room",
    "a bank building with yellow caution tape and a 'restricted' barrier, overcast",
    "a bank vault door with a giant clamp on it, loan stamps locked inside a glass case, red warning light",
    "taxpayers' coins pouring from many small hands into a cracked bank vault",
    "several small bank buildings merging into one large building, last small bank left alone in the rain",
    "chains breaking off a bank's front doors, morning sunlight breaking through",
    "an empty bank vault with open safe deposit boxes, dust, single light bulb",
    "a mountain of unpaid loan files in a basement, debt collector silhouette",
    "a city skyline of corporate towers with lights going out one by one, night",
    "loose diamonds scattered on a dark velvet table next to an empty passport and an airplane ticket",
    "a dark telecom tower in fog with broken cables, a red fraud stamp on a document",
    "a Supreme Court style colonnade at dusk, dramatic shadows",
    "a 1990s Chennai street with a bank branch and a film studio poster billboard, silhouettes",
    "a judge's gavel striking, prison cell bars in background, dramatic light",
    "a stamped court verdict page under a desk lamp, red seal",
    "a steel plant blueprint and a map of Tanzania on a desk, money transfer arrows glowing",
    "a bank boardroom with an empty chairman's chair under a spotlight",
    "a grand Indian supreme court interior, empty, sunlight through tall windows",
    "a textile mill with fabric rolls and idle looms, dust and dim light",
    "unfinished Mumbai apartment towers, half built, cranes against a smoggy sunset",
    "a files cabinet labelled case closed, a gavel and a cleared verdict, calm light",
    "a detective's evidence board with strings, photos replaced by silhouettes and bank icons",
    "a central bank building with an imposing seal, stern stone facade, overcast sky",
    "a model house on a desk with a builder's contract and a frustrated homebuyer silhouette",
    "a smartphone showing a fraud alert in a dark room, worried silhouette",
    "a mobile phone with SMS notifications and a fee receipt, cold blue light",
    "a stack of government subsidy papers used as loan collateral, red flag",
    "a wall of identity documents and filing cabinets, misplaced paperwork",
    "a stack of rupee notes labelled as a penalty under a regulator's seal, dramatic light",
    "a 'for sale' sign hanging on a grand old bank building, rainy afternoon",
    "a budget briefcase on a desk in a parliament chamber, cameras flashing",
    "a stock market screen with a sharp green spike then a flat line, dark trading room",
    "rows of closed bank branch shutters along a small town street, evening",
    "bank employees with protest placards silhouetted outside a bank, crowd, dusk",
    "a stack of appeal letters on a desk, a woman employee silhouette at a train station",
    "sunrise over the Mumbai skyline, a bank tower catching first light",
    "a rising green graph made of glowing bars over a city at dawn",
    "a stock ticker board showing a low share price, investors' silhouettes walking past",
    "a magnifying glass over a bank building showing cracks in its foundation",
    "a balance scale perfectly level between a gavel and a stack of money",
    "a vast machine of interlocking gears labelled with nothing, grinding slowly, government building behind",
    "a quiet library desk with newspapers, RBI documents and a lamp, end credits mood",
]
assert len(ART) == len(SCENES), (len(ART), len(SCENES))

# ------------------------------------------------------------------ the edit (real footage + motion graphics)
# B-roll per scene: a Pexels search (modern footage) or "archive:<search>" for public-domain archive film.
BROLL = [
    "official letter documents desk", "indian currency money counting", "padlock chain door", "mumbai skyline",
    "documents desk reading", "mumbai street night", "archive:bombay india 1930s", "archive:british india 1920s",
    "archive:india street 1920s", "old books library", "archive:british india colonial", "spinning wheel cotton",
    "archive:bombay 1930s", "old coins", "archive:india 1930s market", "old ship sea", "candle dark",
    "archive:india 1960s", "yangon street", "archive:india 1969", "indian village farmers", "government office files",
    "credit card payment", "london night traffic", "stock trading screens", "london street fog", "empty office papers",
    "prison bars", "courtroom", "money falling", "construction site abandoned", "money vault",
    "flashlight dark warehouse", "stock market graph", "storm lightning city", "accounting calculator",
    "scales justice", "red alarm light", "police tape", "padlock chain door", "coins pouring", "rain window city", "sunrise city",
    "empty bank vault", "mumbai traffic", "corporate buildings night", "diamonds", "telecom tower",
    "court building", "chennai street", "judge gavel", "signing documents", "steel factory", "empty boardroom",
    "supreme court india", "textile factory", "unfinished building mumbai", "files cabinet office",
    "investigation board", "reserve bank india", "house keys contract", "phone scam message", "smartphone sms",
    "government documents", "id documents office", "rupee notes", "for sale sign", "parliament india",
    "stock market screen", "closed shops street", "protest crowd india", "train station india", "mumbai sunrise",
    "growth chart", "stock ticker", "magnifying glass", "balance scale", "gears machine", "newspaper reading",
]
assert len(BROLL) == len(SCENES), len(BROLL)


# Scenes shown as real-looking paper documents (with an optional stamp slammed on), and as animated maps.
DOCS = {28: "ACQUITTED", 35: "", 36: "", 38: "RESTRICTED", 42: "LIFTED", 47: "FRAUD", 49: "", 50: "CONVICTED",
        51: "", 53: "", 54: "DISCHARGED", 55: "", 56: "", 57: "NO EVIDENCE", 60: "PENALTY", 61: "PENALTY",
        62: "PENALTY", 63: "PENALTY", 64: "PENALTY", 69: "", 26: "LIQUIDATED", 27: ""}
PLACES = {"Bombay": (72.88, 19.08), "London": (-0.13, 51.51), "Rangoon": (96.16, 16.84),
          "Dar es Salaam": (39.28, -6.80), "Delhi": (77.21, 28.61), "Lagos": (3.38, 6.52), "Khartoum": (32.56, 15.50)}
MAPS = {15: ("Bombay", ["London", "Rangoon"]), 18: ("Bombay", ["Rangoon"]), 24: ("London", ["Lagos", "Khartoum"]),
        25: ("London", ["Bombay"]), 52: ("Bombay", ["Dar es Salaam"])}

# Real photographs (Wikimedia Commons, public domain or CC, credited in the description) used as the scene's footage.
PHOTOS = {3: "Central Bank of India building Mumbai", 6: "Bombay 1900 photograph", 7: "Bombay 1890s street",
          8: "Sorabji Pochkhanawala", 9: "Chartered Bank of India Australia and China", 11: "Swadeshi movement 1905",
          12: "Pherozeshah Mehta", 16: "Bombay 1930s Flora Fountain", 18: "Rangoon 1960s", 19: "Indira Gandhi 1969",
          20: "Indian farmers 1970s", 27: "Central Bureau of Investigation headquarters New Delhi",
          44: "Central Bank of India branch", 46: "Nirav Modi", 49: "Nungambakkam Chennai",
          53: "Supreme Court of India building", 59: "Reserve Bank of India headquarters Mumbai",
          60: "Reserve Bank of India building#1", 67: "Nirmala Sitharaman", 68: "Bombay Stock Exchange building",
          70: "bank employees strike India", 72: "Nariman Point Mumbai", 74: "Central Bank of India branch#1",
          10: "Bombay 1900s bank building", 15: "Bombay 1920s Fort district", 24: "City of London 1980s",
          26: "London Bridge 1980s", 28: "Delhi High Court building", 30: "thermal power plant India",
          31: "North Block New Delhi", 50: "Madras High Court", 52: "steel plant India",
          55: "textile mill India", 56: "Mumbai high rise construction", 61: "ATM India",
          63: "Reserve Bank of India#2", 69: "bank branch India village", 73: "Mumbai skyline night"}

# Real press reports, shown as press clippings with the headline exactly as published (outlet and date credited).
NEWS = {34: ("Central Bank of India Q4 loss widens to Rs 2,477 cr on high provisioning", "Business Standard / PTI", "15 May 2019"),
        36: ("Central Bank of India reports higher Rs 6,430-cr loss for FY19 due to NPA divergence", "Business Standard / PTI", "19 Nov 2019"),
        40: ("PSB recapitalisation: Govt to inject Rs 2,350 crore into Central Bank of India", "Business Standard", "20 Sep 2018"),
        42: ("RBI takes Central Bank of India out of PCA framework", "Business Standard", "20 Sep 2022"),
        47: ("Central Bank of India declares RCom subsidiary Reliance Telecom loan accounts as fraud", "Angel One News", "Dec 2025"),
        54: ("SC rejects CBI plea challenging discharge of Central Bank of India's ex-CMD in loan fraud case", "ETV Bharat", "16 Oct 2024"),
        55: ("CBI books textile major S Kumars in Rs 1,245 crore loan fraud case", "Business Standard / PTI", "13 Apr 2022"),
        57: ("CBI finds no bank officials' role in Rs 5,758 crore HDIL loan fraud case", "Free Press Journal", "2026")}

# Custom 3D shots (longform/blender/hero.py) replace stock footage wherever the scene has no real archive photo or film.
# Each shot exists in two camera variants; the same shot never plays twice in a row.
_HERO_KEYS = [("letter", "letter_desk"), ("signing", "letter_desk"), ("documents", "letter_desk"),
              ("file", "loan_files"), ("papers", "loan_files"), ("currency", "notes_stack"), ("money", "notes_stack"),
              ("coins", "notes_stack"), ("vault", "vault_door"), ("calculator", "ledger_red"), ("accounting", "ledger_red"),
              ("graph", "chart_crash"), ("stock", "chart_crash"), ("court", "courtroom"), ("judge", "courtroom"),
              ("justice", "courtroom"), ("prison", "stamp"), ("police", "stamp"), ("alarm", "stamp"),
              ("diamond", "passport"), ("london", "passport"), ("ship", "passport"), ("padlock", "shutter"),
              ("shutter", "shutter"), ("boardroom", "boardroom"), ("office", "boardroom"), ("signing", "boardroom"),
              ("bank", "bank_facade"), ("building", "bank_facade"), ("corporate", "bank_facade"), ("factory", "loan_files"),
              ("street", "globe"), ("yangon", "globe"), ("village", "globe"), ("telecom", "chart_crash")]
_HERO_ALL = ["bank_facade", "ledger_red", "notes_stack", "letter_desk", "chart_crash", "vault_door", "loan_files",
             "boardroom", "stamp", "courtroom", "passport", "shutter", "counter_grille", "globe"]
HERO3D, _last, _uses = {}, None, {}
for _i, _q in enumerate(BROLL):
    if _q.startswith("archive:") or _i in PHOTOS or _i in MAPS:
        _last = None
        continue
    _s = next((v for k, v in _HERO_KEYS if k in _q.lower()), _HERO_ALL[_i % len(_HERO_ALL)])
    if _s == _last:
        _s = _HERO_ALL[(_HERO_ALL.index(_s) + 3) % len(_HERO_ALL)]
    _uses[_s] = _uses.get(_s, 0) + 1
    HERO3D[_i] = f"{_s}_{(_uses[_s] - 1) % 2}"
    _last = _s

# Story 3D shots built for this film (figures and headlines drawn from the scenes they sit under).
HERO3D.update({2: "timeline_rail_0", 37: "timeline_rail_1", 35: "divergence_0", 36: "divergence_1", 38: "pca_cage_0",
               42: "pca_cage_1", 48: "evidence_board_1", 58: "evidence_board_0", 4: "newspapers_1", 77: "newspapers_0"})


# ------------------------------------------------------------------ interviews (published press interviews, quoted briefly)
def _insert_after(marker, scene, broll="official documents desk"):
    """Insert a scene after the one whose card text starts with `marker`, shifting every scene-indexed dict."""
    at = next(k for k, s in enumerate(SCENES) if s[0].startswith(marker)) + 1
    for lst in [v for v in globals().values() if isinstance(v, list) and v is not SCENES and len(v) == len(SCENES)]:
        lst.insert(at, broll)                      # keep per-scene lists (BROLL) aligned
    SCENES.insert(at, scene)
    for d in [v for v in globals().values() if isinstance(v, dict) and v and all(isinstance(k, int) for k in v)]:
        moved = {(k + 1 if k >= at else k): v for k, v in d.items()}
        d.clear(); d.update(moved)


_insert_after("card|The taxpayer steps in", (
    "quote|'The return on assets is also positive (0.19 per cent)'|Pallav Mohapatra, CEO, to Business Standard, February 2021",
    "In February 2021, the bank's outgoing chief executive, Pallav Mohapatra, told Business Standard the bank was out of the mess. "
    "His proof was a return on assets of just zero point one nine percent. Positive, yes. But barely."))
_insert_after("card|20 September 2022", (
    "quote|'The PCA framework helped the bank grow in a more orderly and controlled way'|M.V. Rao, MD & CEO, to Business Standard, September 2022",
    "Three days after the restrictions were lifted, the bank's managing director, M. V. Rao, told Business Standard that the five years under PCA "
    "had helped the bank grow in a more orderly and controlled way. Five years of emergency brakes, described as discipline."))
SOURCES += [
    "Business Standard interview, Pallav Mohapatra (28 Feb 2021): https://www.business-standard.com/amp/article/finance/central-bank-of-india-is-out-of-mess-stage-set-for-pca-exit-ceo-121022800310_1.html",
    "Business Standard interview, M.V. Rao (23 Sep 2022): https://www.business-standard.com/amp/article/finance/we-re-looking-to-hire-1-700-bankers-this-year-central-bank-of-india-md-122092300166_1.html",
]

# ------------------------------------------------------------------ the bank's own annual report (FY2019-20, filed with BSE/NSE)
PHOTOS[next(k for k, s in enumerate(SCENES) if s[0].startswith("card|The RBI's 'divergence' finding"))] = "file:docs/ar2020_divergence.jpg"
_insert_after("title|Chapter 6", (
    "card|In the bank's own words|FY 2019-20: frauds of ₹3,994 crore, in 900 cases|The year before: ₹2,895 crore, in 650 cases|₹3,984 crore of it: just 101 loan accounts",
    "Before we name names, look at what the bank itself admitted. Its annual report for 2019-20 says frauds worth three thousand nine hundred and ninety four crore rupees "
    "were reported that year, across nine hundred cases. The year before, it was two thousand eight hundred and ninety five crore. "
    "And almost all of that money, three thousand nine hundred and eighty four crore, sat in just one hundred and one loan accounts. "
    "Not stolen cash from branches. Big loans, declared as fraud."))
PHOTOS[next(k for k, s in enumerate(SCENES) if s[0].startswith("card|In the bank's own words"))] = "file:docs/ar2020_frauds.jpg"
SOURCES += ["Central Bank of India, Annual Report 2019-20, Schedule 18 notes 17 (frauds) and 22 (divergence): "
            "https://www.bseindia.com/xml-data/corpfiling/AttachHis/ab20157a-db38-43c8-9711-ab4c91125085.pdf"]

# RBI's own press release lifting PCA (rbi.org.in, 20 Sep 2022) replaces the newspaper clipping on that scene
_pca = next(k for k, s in enumerate(SCENES) if s[0].startswith("card|20 September 2022"))
PHOTOS[_pca] = "file:docs/rbi_pca_lifted_2022.jpg"; NEWS.pop(_pca, None)
SOURCES += ["RBI press release 2022-2023/897, PCA Framework – Central Bank of India (20 Sep 2022): https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=54395"]

# Cold open: the cage first (the thumbnail's promise lands in the first 3 seconds), then the RBI letter.
HERO3D[0] = "pca_cage_0"; HERO3D[1] = "letter_desk_0"

# Story pass 2: tell the people's story in scenes (present tense, what they saw and did), not as encyclopedia lines.
# Facts are unchanged from the versions above; only the telling changed.
_STORY = {
    7: "Bombay. The end of the nineteenth century. Indians are putting their savings into the city's banks. But walk inside "
       "any of the big ones, and every person making a decision is British. Indians can deposit money. They cannot run the bank.",
    8: "In 1881, a boy named Sorabji Pochkhanawala is born in this city. When he is six, his father dies. Then the bank holding "
       "the family's savings fails, and most of that money is gone. He is still a child, and he has already learned what it "
       "costs when a bank lets people down.",
    9: "He fails his first university exams and leaves college. His brother finds him a job as a clerk at a British bank, the "
       "Chartered Bank of India, Australia and China. Twenty rupees a month. On his own, he teaches himself banking from a "
       "London journal, sits the exams, and becomes the first Indian ever to qualify as a Certificated Associate of the "
       "Institute of Bankers.",
    10: "It changes nothing. Inside the British bank, he is still a clerk, and he would later describe the racism he faced "
        "there. Seven years in, in 1905, he walks out, and joins the newly formed Bank of India as its accountant.",
    11: "Outside, the country is changing. The swadeshi movement is telling Indians to buy Indian, and build Indian. And "
        "Pochkhanawala asks one question. If we can make our own cloth, why can't we run our own bank?",
    12: "So he builds one. A business associate, Kalianji Vardhaman Jetsey, puts up money. He brings Hindu, Muslim and Parsi "
        "merchants onto one board, and convinces Sir Pherozeshah Mehta, one of the most famous men in Bombay, to be its "
        "chairman. In December 1911, the doors open. The Central Bank of India.",
    13: "In the first week, more than seventy people walk in and open accounts. About one and a half lakh rupees. India now "
        "has a commercial bank owned and run entirely by Indians.",
    24: "London. The early 1980s. A young Indian trader named Rajendra Sethia is being called a billionaire. His company, "
        "ESAL Commodities, moves sugar and other goods across Africa and beyond.",
    26: "Then it all falls apart. Coups in Nigeria and Sudan wreck his trade. In 1984, ESAL goes into liquidation, owing huge "
        "sums. The bank managers who approved his credit are accused of signing off on dubious loans, and regulators in "
        "Britain and India order all three banks to shut their London branches.",
    27: "March 1985. The Central Bureau of Investigation arrests Sethia in India. The charge: cheating the banks, together "
        "with employees at those London branches. He is sent to Delhi's Tihar Jail.",
    52: "Case one. Chennai, October 1996. The bank's own Nungambakkam branch goes to the CBI with a complaint about what "
        "happened inside it. Loans worth more than ten crore rupees have gone to two film companies, Sujatha Films and "
        "G.V. Films, on forged documents. And some of the people accused of making it happen work at the bank.",
    53: "Then everyone waits. Twenty nine years. In August 2025, the verdict finally comes. Two former branch managers, "
        "T.R. Venkatraman and P. Swaminathan, are each sentenced to nine years of rigorous imprisonment. A private person "
        "gets six years, and the company is fined. Four others, including the main accused and three bank officials, never "
        "hear it. They died before the verdict.",
}
for _i, _t in _STORY.items():
    SCENES[_i] = (SCENES[_i][0], _t)

# Story pass 3: chapters 4-6 as scenes. Same facts and the same caveats; only the telling changed.
_STORY3 = {
    30: "Now jump to 2008. India is booming. Power plants, steel mills, highways, telecom networks, and public sector banks "
        "are lending to all of them, in enormous amounts. Then, one by one, the projects stall. Some borrowers are honestly "
        "stuck. Others, investigators will later allege, have moved the money somewhere else entirely.",
    32: "2015. The Reserve Bank of India runs an Asset Quality Review, and it tells every bank the same thing: stop dressing "
        "up failing loans as restructured. Call them what they are. Bad. Across the system, the hidden damage comes pouring out.",
    35: "And this is where it gets uncomfortable. For financial year 2019, the bank tells the public its net bad loans are "
        "about eleven thousand three hundred crore rupees. Then the RBI sends in its own inspectors. Their number: about "
        "thirteen thousand nine hundred crore. More than two and a half thousand crore that the bank's books didn't show. "
        "Bankers have a polite word for this. Divergence.",
    36: "Put the RBI's numbers in, and that year's loss jumps from five thousand six hundred and forty one crore rupees to "
        "six thousand four hundred and thirty crore. And it isn't the first time. The RBI found divergence the year before "
        "too. Under-reporting bad loans is not automatically fraud; banks and regulators can honestly disagree. But two years "
        "running, people are entitled to ask how much they were being told. And by now, the regulator has already pulled the brake.",
    38: "Go back to June 2017. The RBI looks at this bank and sees net bad loans above ten percent, and a bank losing money "
        "on what it owns. So it puts the Central Bank of India under what it calls Prompt Corrective Action.",
    39: "Think of it as the regulator taking the car keys. No large new loans. No dividends. Spending and expansion cut back. "
        "Every move watched. The idea is to stop a weak bank from digging itself any deeper.",
    40: "And someone has to keep it alive. That someone is the government, which means you. September 2018: two thousand "
        "three hundred and fifty crore rupees. March 2021: it is one of four weak banks splitting fourteen thousand five "
        "hundred crore. Those later bonds pay no interest at all, and rating agencies ask how much real capital they even create.",
    41: "February 2021. The bank's outgoing chief, Pallav Mohapatra, sits down with Business Standard and says the bank is out "
        "of the mess. His proof: a return on assets of zero point one nine percent. Positive, yes. Barely.",
    42: "Meanwhile, one by one, the other weak banks leave. Some are quietly merged into bigger banks, and their problems "
        "vanish from view. In September 2021, Indian Overseas Bank and UCO Bank are let out. And the Central Bank of India "
        "is left in the cage alone. The last one.",
    43: "Then, on the twentieth of September, 2022, five years and three months after the brake was pulled, the RBI lets "
        "it go. Net bad loans are under four percent. Capital is above thirteen percent. Even then, the RBI keeps watching, "
        "and the bank has to promise in writing to keep to the rules. The bank survived. But one question is still hanging "
        "in the air. Who borrowed all that money, and why didn't they pay it back?",
    44: "Three days later, the managing director, M. V. Rao, tells Business Standard that the five years helped the bank grow "
        "in a more orderly and controlled way. Five years in the cage. Described as discipline.",
    46: "Before any names, start with the bank's own confession. Open its annual report for 2019-20. Frauds reported that year: "
        "three thousand nine hundred and ninety four crore rupees, across nine hundred cases. The year before: two thousand eight "
        "hundred and ninety five crore. And nearly all of it, three thousand nine hundred and eighty four crore, sits in just "
        "one hundred and one loan accounts. This isn't cash stolen from a counter. These are big loans, declared as fraud.",
    49: "Some names carry a darker history. Gitanjali Gems, linked to Mehul Choksi, the fugitive at the centre of the Punjab "
        "National Bank scam: about two thousand eight hundred crore. Winsome Diamonds, linked to the diamond trader Jatin "
        "Mehta: about fourteen hundred crore. In both cases, the promoters left India. The banks stayed behind with the losses.",
}
for _i, _t in _STORY3.items():
    SCENES[_i] = (SCENES[_i][0], _t)

# Tightening pass: 25 -> ~18 minutes. Same facts and caveats, fewer words (style: Fern-tight, one idea per line).
_TIGHT = {
    14: "And it didn't just exist. It led. A savings scheme for ordinary families in 1921. A department just for women "
        "customers in 1924, when that was almost unheard of. Safe deposit lockers and rupee travellers' cheques by 1926.",
    15: "It grew fast. In 1923 it took over the Tata Industrial Bank. In 1936 it helped create the first Indian exchange "
        "bank abroad, in London. It even reached Rangoon, in Burma.",
    16: "Pochkhanawala was knighted in 1934 and died in 1937. He left behind exactly what he wanted: a large, Indian-run "
        "bank. Within thirty years, it would no longer belong to the people who built it.",
    18: "The first warning came from Burma. In 1963, its military government seized the bank's Burmese business. "
        "Overnight, it was renamed People's Bank Number One.",
    19: "Six years later, it happened at home. On the nineteenth of July, 1969, Indira Gandhi's government nationalised "
        "fourteen of India's biggest banks. The Central Bank of India was one of them. A bank built so Indians could control "
        "their own money was now controlled by the government.",
    20: "The goal was to get credit to farmers, small businesses and villages, and in many ways it worked. Branches spread "
        "across rural India.",
    21: "But it also planted the problem that runs through the rest of this story. When the government owns a bank, it "
        "picks the bosses, it can lean on who gets loans, and the taxpayer covers the losses.",
    22: "For a while, the bank still innovated. In 1980 it was one of the first in India to issue a credit card, with Visa. "
        "But in London, a young trader was about to drag three Indian banks into one of the strangest cases of the decade.",
    31: "The government had to put fresh capital into the bank as early as 2009. The real storm was still coming.",
    47: "So where did the money go? By 2026, according to The Pioneer, the bank was chasing about one point four four lakh "
        "crore rupees in defaults, through nearly five thousand recovery cases.",
    55: "Case two. Electrotherm India. In 2010 and 2011, the bank lent it money for a steel plant in Tanzania. The CBI "
        "alleged that about two hundred and forty seven crore rupees meant for raw materials was moved to other accounts "
        "and to builders. The total alleged scam: about four hundred and thirty seven crore.",
    57: "The courts disagreed. The Gujarat High Court discharged him, and in October 2024 the Supreme Court upheld that. "
        "Fast processing alone is not a crime, the judges said, and suspicion is not enough. The former chairman is cleared. "
        "Where that money went is a separate question.",
    58: "Case three. In 2022, the CBI booked the textile company S Kumars Nationwide and fourteen others over an alleged "
        "fraud of about twelve hundred and forty five crore rupees on a group of banks that included the Central Bank of "
        "India. This one is about the borrower, not bank staff.",
    59: "Case four. HDIL, the real estate company of the Wadhawan family, the same family behind the PMC Bank collapse. "
        "It borrowed three hundred and forty six crore rupees from the bank.",
    60: "In September 2026, the CBI told a court it found no evidence that any bank official was involved. The cheating "
        "case against HDIL and the Wadhawans continues.",
    61: "So, the pattern. Bank staff were convicted in one old case. In the others, the bank's people were cleared, and the "
        "borrowers stand accused. Which leaves a harder question: how did so many bad borrowers get so much money? "
        "And while the courts moved slowly, the regulator kept finding problems of its own.",
    62: "Chapter eight. What the regulator found. These are not allegations. They are official RBI penalties.",
    63: "Five fines between 2020 and 2026. Housing loans paid out in a way that left home buyers exposed to builders.",
    64: "Fraud victims who were not refunded within the ten days the rules require.",
    65: "Fraud accounts not reported to the RBI on time. Customers charged flat fees for SMS alerts.",
    66: "The biggest, in June 2024: one crore, forty five and a half lakh rupees. A loan secured only against government "
        "subsidies, which the rules restrict. And, once again, fraud victims not refunded on time.",
    67: "And in March 2026: customers' KYC records not uploaded on time, and duplicate basic accounts opened.",
    68: "About three point eight crore rupees in total. Small money for a bank this size. But the same failure, not refunding "
        "fraud victims on time, shows up twice, two years apart. Then the government made an announcement that put the "
        "bank's very future in doubt.",
    70: "February 2021. The Finance Minister announces that two public sector banks will be privatised. By June, reports say "
        "the government's think tank has picked the Central Bank of India as one of them. The bank Pochkhanawala built for "
        "Indians is now a candidate for sale.",
    72: "In May 2022, Reuters reports a plan to shut or merge about six hundred loss-making branches. The bank says no such "
        "decision has been made. The unions don't believe it.",
    73: "Around the same time, about three thousand three hundred clerical staff are transferred, many far from home. The "
        "employees' union calls it a breach of a signed settlement. Staff go on strike, twice.",
    74: "Nine hundred and seventy two employees appeal, about two hundred and fifty of them women. Management's side was "
        "never reported in detail. But a bank fighting its own staff while trying to escape the cage is not a healthy one. "
        "So, did it actually recover?",
    77: "But look closer. The share price is around thirty four rupees, below the bank's book value. Investors still don't "
        "fully trust it. And taxpayers still own most of it.",
    78: "So, is the Central Bank of India shady? Here's the record. Bank managers convicted in at least one case. Enormous "
        "sums lent to borrowers who defaulted, some accused of diverting the money. Bad loans under-reported two years "
        "running. And repeated fines, including for failing fraud victims.",
    79: "And the other side. Its former chairman, cleared by the Supreme Court. No role found for bank officials in the "
        "HDIL case. The man at the centre of the London scandal, acquitted. And a bank that crawled back from six straight "
        "years of losses.",
    80: "Maybe the biggest problem isn't one villain. It's a system. Loans that should never have been given. Cases that "
        "take thirty years. A bank run by government appointees and rescued with public money whenever it fails. Sorabji "
        "Pochkhanawala built this bank because a failing bank wiped out his family's savings. A century later, the people "
        "paying for this bank's failures were, once again, ordinary Indians. So the question is simple. Who is this bank "
        "really protecting?",
}
for _i, _t in _TIGHT.items():
    SCENES[_i] = (SCENES[_i][0], _t)
_TIGHT2 = {
    3: "And this was no shady lender in a back room. This was the Central Bank of India, founded in 1911 by a young clerk "
       "who believed Indians should run their own money. So how did a bank born out of the freedom movement end up here? "
       "Hold on to one detail: why its founder wanted it in the first place. At the very end, that reason comes back.",
    28: "Here's the twist. The case dragged on for thirty four years. In August 2019, a Delhi court acquitted Sethia of all "
        "charges: in all that time, the CBI had not produced a single witness. An Indian bank lost its London presence, and "
        "the case behind it went nowhere. But London was a warm-up. The real damage was twenty years away.",
    33: "Watch the profits. Six hundred crore rupees in 2015. Then a loss of fourteen hundred crore. Then twenty four "
        "hundred. Then fifty one hundred. Then fifty six hundred. Six years of losses in a row.",
    34: "At the worst point, in March 2018, more than twenty one percent of everything the bank had lent had gone bad. "
        "A healthy bank keeps that in the low single digits.",
    48: "The list reads like a who's who of Indian corporate collapses. Videocon, about twenty five thousand crore. "
        "Reliance Communications group companies, about four thousand four hundred crore. Punj Lloyd. Lanco. Rolta. "
        "Being on this list means a company defaulted. It does not, by itself, mean fraud.",
    50: "In December 2025, the bank classified the loans of Reliance Telecom, an RCom subsidiary, as fraud. RCom says those "
        "transactions date from before its insolvency. Defaults are one thing. But some of these loans ended up in front of "
        "judges, and one put the bank's own former chairman in a CBI charge-sheet.",
    54: "Not an allegation. A conviction. Bank managers helped cause a loss to their own bank. But twenty nine years from "
        "complaint to verdict, and four of the accused never faced judgement at all.",
    76: "Here's the part most angry videos leave out. On paper, the bank looks far healthier today. A profit every year "
        "since 2022: four thousand three hundred and sixty nine crore rupees in 2026. Bad loans down to about two point "
        "four percent.",
    81: "Every source is in the description. If we got something wrong, tell us in the comments and we'll correct it. "
        "For more stories about how money really works in India, subscribe to FinanceHubW.",
}
for _i, _t in _TIGHT2.items():
    SCENES[_i] = (SCENES[_i][0], _t)

# (Protest photos tried: Wikimedia Commons has no licensed photos of Indian bank-union strikes, so none are used
# and no "file photo" label is shown.)

# Emotional pass: real, sourced human stakes (no invented people, no names of private individuals).
_HEART = {
    40: "And someone has to keep it alive. That someone is the government, which means you. September 2018: two thousand "
        "three hundred and fifty crore rupees. March 2021: it is one of four weak banks splitting fourteen thousand five "
        "hundred crore. Split that one year's loss across the country, and it's more than forty rupees for every person "
        "in India. Your parents. Your grandparents. You.",
    59: "Case four. HDIL, the real estate company of the Wadhawan family. In 2019, HDIL's collapse helped bring down PMC "
        "Bank, and the RBI capped what its depositors could withdraw from their own accounts at one thousand rupees. "
        "Families stood outside, locked out of their own savings. HDIL had also borrowed three hundred and forty six crore "
        "rupees from the Central Bank of India.",
    64: "Picture it. Money vanishes from your account, in a fraud you had nothing to do with. The rules say the bank must "
        "put it back, at least temporarily, within ten days. At the Central Bank of India, the RBI found, that did not happen.",
    66: "The biggest, in June 2024: one crore, forty five and a half lakh rupees. A loan secured only against government "
        "subsidies, which the rules restrict. And, once again, people who had been robbed were left waiting for their money.",
    73: "Around the same time, about three thousand three hundred clerical staff are transferred, many far from home. "
        "The union's general secretary, C.H. Venkatachalam, put it bluntly: management, he said, wants freedom to "
        "transfer employees from one station to another. The union calls it a breach of a signed settlement. Staff go on "
        "strike, twice.",
}
for _i, _t in _HEART.items():
    SCENES[_i] = (SCENES[_i][0], _t)

# Branded intro (HyperFrames plate on the title scene) and a 22 s end screen for YouTube end-screen elements.
HOLD = {5: 7.0, len(SCENES) - 1: 22.0}

# ---------------------------------------------------------------------------------------------------------------
# The 14-minute cut: three acts, seven chapters, the bank as the protagonist. Bridges rewritten where scenes were cut,
# then every per-scene table is re-indexed to the kept scenes (ORIG maps new index -> old index).
_BRIDGE = {
    21: "The goal was to get credit to farmers, small businesses and villages, and branches spread across rural India. "
        "But it also planted the problem that runs through the rest of this story. When the government owns a bank, it "
        "picks the bosses, it can lean on who gets loans, and the taxpayer covers the losses. The first test came in London.",
    24: "London. The early 1980s. A young Indian trader named Rajendra Sethia is being called a billionaire. His company, "
        "ESAL Commodities, runs on credit, and much of it comes from the London branches of three Indian public sector "
        "banks: Punjab National Bank, Union Bank of India, and the Central Bank of India.",
    49: "Some names carry a darker history. Gitanjali Gems, linked to Mehul Choksi, the fugitive at the centre of the "
        "Punjab National Bank scam: about two thousand eight hundred crore. Winsome Diamonds, linked to the diamond trader "
        "Jatin Mehta: about fourteen hundred crore. In both cases, the promoters left India. And in a few cases, the trail "
        "led inside the bank itself.",
    55: "Case two. Electrotherm India. In 2010 and 2011, the bank lent it money for a steel plant in Tanzania. The CBI "
        "alleged that about two hundred and forty seven crore rupees was moved to other accounts and to builders, and in "
        "2014 it charge-sheeted seven people, including the bank's own former chairman, Srinivas Sridhar.",
    64: "Then the regulator's own findings. Between 2020 and 2026, the RBI fined the bank five times. Picture it. Money "
        "vanishes from your account, in a fraud you had nothing to do with. The rules say the bank must put it back, at "
        "least temporarily, within ten days. At the Central Bank of India, the RBI found, that did not happen.",
    73: "Around the same time, about three thousand three hundred clerical staff are transferred, many far from home. "
        "The union's general secretary, C.H. Venkatachalam, put it bluntly: management, he said, wants freedom to "
        "transfer employees from one station to another. Staff go on strike, twice. So, did the bank actually recover?",
    75: "Chapter seven. The comeback?",
}
for _i, _t in _BRIDGE.items():
    SCENES[_i] = (SCENES[_i][0], _t)
SCENES[75] = ("title|Chapter 7|The Comeback?", SCENES[75][1])
SCENES[45] = ("title|Chapter 6|The Money and the Cases", "Chapter six. The money, and the cases.")

_CUT = {2, 4, 15, 20, 22, 25, 31, 41, 50, 51, 56, 58, 62, 63, 65, 67, 69, 71, 72, 74}
ORIG = [i for i in range(len(SCENES)) if i not in _CUT]
_new = {o: n for n, o in enumerate(ORIG)}
SCENES = [SCENES[o] for o in ORIG]
BROLL = [BROLL[o] for o in ORIG]
ART = [ART[o] for o in ORIG]
for _name in ("DOCS", "MAPS", "PHOTOS", "NEWS", "HERO3D"):
    globals()[_name] = {_new[k]: v for k, v in globals()[_name].items() if k in _new}
HOLD = {_new[5]: 7.0, len(SCENES) - 1: 22.0}

# Final tightening to ~14 minutes (keyed by the ORIGINAL scene numbers).
_T14 = {
    3: "And this was no shady lender. This was the Central Bank of India, founded in 1911 by a young clerk who believed "
       "Indians should run their own money. Hold on to that. At the very end, it comes back.",
    9: "He fails his first university exams and becomes a clerk at a British bank, on twenty rupees a month. On his own, "
       "he studies banking and becomes the first Indian to qualify as a Certificated Associate of the Institute of Bankers.",
    12: "So he builds one. He brings Hindu, Muslim and Parsi merchants onto one board, and convinces Sir Pherozeshah Mehta, "
        "one of the most famous men in Bombay, to be its chairman. In December 1911, the doors open. The Central Bank of India.",
    28: "Here's the twist. The case dragged on for thirty four years. In August 2019, a Delhi court acquitted Sethia: in "
        "all that time, the CBI had not produced a single witness. But London was a warm-up. The real damage was twenty years away.",
    35: "And this is where it gets uncomfortable. For 2019, the bank told the public its net bad loans were about eleven "
        "thousand three hundred crore rupees. The RBI's own inspectors found about thirteen thousand nine hundred. Bankers "
        "have a polite word for that gap. Divergence.",
    36: "Put the RBI's numbers in, and that year's loss jumps from five thousand six hundred and forty one crore to six "
        "thousand four hundred and thirty crore. And it happened the year before too. Under-reporting is not automatically "
        "fraud. But two years running, people are entitled to ask how much they were being told.",
    40: "And someone has to keep it alive. That someone is you. Thousands of crores of taxpayer money, in 2018 and again in "
        "2021. Split that one year's loss across the country, and it's more than forty rupees for every person in India. "
        "Your parents. Your grandparents. You.",
    43: "Then, in September 2022, five years and three months after the brake was pulled, the RBI lets it go. The bank "
        "survived. But one question is still hanging in the air. Who borrowed all that money, and why didn't they pay it back?",
    46: "Start with the bank's own confession. Its annual report for 2019-20 lists frauds of three thousand nine hundred and "
        "ninety four crore rupees, across nine hundred cases. Nearly all of it sits in just one hundred and one loan accounts. "
        "Not cash stolen from a counter. Big loans, declared as fraud.",
    53: "Then everyone waits. Twenty nine years. In August 2025, two former branch managers are each sentenced to nine years "
        "of rigorous imprisonment. Four of the accused, including three bank officials, never hear the verdict. They died first.",
    59: "Case three. HDIL. In 2019, HDIL's collapse helped bring down PMC Bank, and the RBI capped what its depositors could "
        "withdraw from their own accounts at one thousand rupees. Families stood outside, locked out of their own savings. "
        "HDIL had also borrowed three hundred and forty six crore rupees from the Central Bank of India.",
    80: "Maybe the biggest problem isn't one villain. It's a system. Loans that should never have been given. Cases that take "
        "thirty years. A bank rescued with public money whenever it fails. Sorabji Pochkhanawala built this bank because a "
        "failing bank wiped out his family's savings. A century later, ordinary Indians were paying for its failures again. "
        "Balance sheets can recover. But can trust?",
}
for _o, _t in _T14.items():
    SCENES[ORIG.index(_o)] = (SCENES[ORIG.index(_o)][0], _t)
_T14b = {
    10: "It changes nothing. Inside the British bank, he is still a clerk. In 1905, he walks out.",
    14: "And it led. A savings scheme for ordinary families in 1921. A department just for women customers in 1924, "
        "when that was almost unheard of.",
    16: "Pochkhanawala died in 1937, leaving exactly what he wanted: a large, Indian-run bank. Within thirty years, it "
        "would no longer belong to the people who built it.",
    26: "Then it all falls apart. Coups in Nigeria and Sudan wreck his trade. In 1984, ESAL collapses, owing huge sums, "
        "and regulators order all three banks to shut their London branches.",
    27: "March 1985. The CBI arrests Sethia in India for cheating the banks. He is sent to Tihar Jail.",
    30: "Now jump to 2008. India is booming, and public sector banks are lending to power plants, steel mills and highways "
        "in enormous amounts. Then the projects stall. Some borrowers are honestly stuck. Others, investigators will later "
        "allege, have moved the money somewhere else.",
    32: "2015. The RBI tells every bank: stop dressing up failing loans. Call them what they are. The hidden damage comes "
        "pouring out.",
    38: "June 2017. Net bad loans above ten percent, and losses. The RBI puts the Central Bank of India under Prompt "
        "Corrective Action.",
    42: "One by one, the other weak banks leave. Some are quietly merged away. In 2021, Indian Overseas Bank and UCO Bank "
        "are let out. The Central Bank of India is left in the cage alone. The last one.",
    52: "Case one. Chennai, 1996. More than ten crore rupees in loans go to two film companies, on forged documents. And "
        "some of the people accused work at the bank.",
    57: "In October 2024, the Supreme Court upheld his discharge. Suspicion, the judges said, is not enough. The former "
        "chairman is cleared.",
    61: "So, the pattern. Bank staff convicted in one old case. In the others, the bank's people cleared, and borrowers "
        "accused. Which leaves the harder question: how did so many bad borrowers get so much money?",
    66: "And again in June 2024, the biggest fine: people who had been robbed were left waiting for their money.",
    68: "About three point eight crore rupees in fines. Small money for a bank this size. Then the government made an "
        "announcement that put its very future in doubt.",
    70: "February 2021. The government announces two public sector banks will be privatised, and reports say the Central "
        "Bank of India is one of them. The bank built for Indians is now a candidate for sale.",
    76: "Here's the part most angry videos leave out. On paper, the bank looks far healthier today. A profit every year "
        "since 2022. Bad loans down to about two point four percent.",
    78: "So, is the Central Bank of India shady? Managers convicted in at least one case. Huge sums lent to borrowers who "
        "defaulted. Bad loans under-reported two years running. Repeated fines.",
    79: "And the other side. Its former chairman, cleared by the Supreme Court. The man at the centre of the London scandal, "
        "acquitted. And a bank that crawled back from six straight years of losses.",
    81: "Every source is in the description. If we got something wrong, tell us, and we'll correct it.",
}
for _o, _t in _T14b.items():
    SCENES[ORIG.index(_o)] = (SCENES[ORIG.index(_o)][0], _t)
# Labels that the new order made wrong, and the safer founding phrasing.
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("card|Case 4: HDIL"):
        SCENES[_k] = (_s.replace("Case 4: HDIL", "Case 3: HDIL"), _t)
    if _s.startswith("card|Central Bank of India|Founded 1911 as India's first"):
        SCENES[_k] = ("card|Central Bank of India|Founded 1911 with Indian capital, run by Indians", _t)
    if _s.startswith("quote|Bank officials 'abused"):
        SCENES[_k] = (_s, "Not an allegation. A conviction. Bank managers helped cause a loss to their own bank.")

# 10/10 pass: public trust as the spine; 2015 hinge; no overbroad "you".
HINGE = next(k for k, (s, _) in enumerate(SCENES) if s.startswith("card|The Asset Quality Review"))
SCENES[0] = (SCENES[0][0], "In one year, a government bank in India lost six thousand, four hundred and thirty crore "
             "rupees. The regulator locked it in a cage for five years. And the bill went to the public.")
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("stat|₹1.44 lakh crore"):
        SCENES[_k] = (_s, "For millions, a bank is where trust becomes tangible. So where did the money go? By 2026, "
                      "according to The Pioneer, the bank was chasing about one point four four lakh crore rupees in "
                      "defaults, through nearly five thousand recovery cases.")
    if _s.startswith("card|The real story"):
        SCENES[_k] = (_s, _t.replace("Balance sheets can recover. But can trust?", "Recovery can be measured. Trust can't."))
SOUND2 = True

# 100-plan pass (Dec 2026): sourced counter, divergence explained, Ch5 chronology, Sethia told once, The Verdict act.
_old = SCENES
_ed = {
    21: (None, _old[21][1] + " The case would drag on for decades. But London was a warm-up. The real damage was twenty years away."),
    27: ("stat|21.48%|gross bad loans, March 2018|Then 19.29% (March 2019) and 18.92% (March 2020)", None),
    29: ("stat|₹5,641 cr → ₹6,430 cr|FY19 loss, before and after the RBI's review|+₹789 cr = bigger provisions, not new bad loans · disclosed Nov 2019",
         "Put the RBI's numbers in, and that year's loss jumps from five thousand six hundred and forty one crore to six thousand "
         "four hundred and thirty crore. The extra seven hundred and eighty nine crore is money the bank should have set aside "
         "for loans already gone bad. Under-reporting is not automatically fraud. But it happened two years running."),
    52: (None, "About three point eight crore rupees in fines. Small money for a bank this size. So, did the bank ever recover?"),
    54: (None, _old[54][1].replace("So, did the bank actually recover?", "And through all of it, the bank stayed in the cage.")),
}
_NEW = {
    "VT": ("title|Chapter 8|The Verdict", "Chapter eight. The verdict."),
    "V1": ("card|Three cases, three outcomes|Chennai: bank managers convicted, 9 years (Aug 2025)|Electrotherm: ex-chairman discharged, Supreme Court agrees (Oct 2024)|HDIL: CBI finds no evidence against bank officials (2026)",
           "So, is the Central Bank of India shady? Look at the three cases again. In Chennai, bank managers were convicted. In "
           "Electrotherm, the former chairman was discharged, and the Supreme Court agreed. In HDIL, investigators found no evidence "
           "against bank staff. Three cases. Three different answers. The fraud was systemic. The accountability was not."),
    "V2": ("card|August 2019: Acquitted|Rajendra Sethia, after 34 years|The CBI produced no witness and no incriminating evidence",
           "And London? After thirty four years, in August 2019, a Delhi court acquitted Rajendra Sethia. In all that time, the "
           "case never produced a single witness against him."),
    "V3": ("card|Who is still holding the loss?|₹1.44 lakh crore in defaults still being chased|4,903 recovery cases (Jan 2026)|Taxpayers still own about 81%",
           "Which leaves the last question. Who is still holding the loss? About one point four four lakh crore rupees in defaults, "
           "still being chased through nearly five thousand cases. And a bank that still mostly belongs to the taxpayer. "
           "The profit came back. The loss did not."),
}
_ORDER = (list(range(0, 22)) + list(range(23, 34)) + [53, 34, 54, 35, 36] + list(range(37, 53)) + [55, 56, 57]
          + ["VT", "V1", "V2", "V3", 60, 61])
_src = {"VT": 55, "V1": 58, "V2": 22, "V3": 39}  # which old scene's visuals a new one borrows
SCENES, _B, _A = [], [], []
for _o in _ORDER:
    if isinstance(_o, str):
        SCENES.append(_NEW[_o]); _b = _src[_o]
    else:
        _s, _t = _old[_o]; _e = _ed.get(_o, (None, None))
        SCENES.append((_e[0] or _s, _e[1] or _t)); _b = _o
    _B.append(BROLL[_b]); _A.append(ART[_b])
BROLL, ART = _B, _A
for _name in ("DOCS", "MAPS", "PHOTOS", "NEWS", "HERO3D"):
    _d = globals()[_name]
    globals()[_name] = {n: _d[_src.get(o, o)] for n, o in enumerate(_ORDER) if _src.get(o, o) in _d and not (o == "VT")}
HOLD = {3: 7.0, len(SCENES) - 1: 22.0}
HINGE = next(k for k, (s, _) in enumerate(SCENES) if s.startswith("card|The Asset Quality Review"))
STAT_FROM = {0: 5641.0}

# One ending (locked 8 Dec): the film's last spoken line is "The profit came back. The loss did not."
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("card|Who is still holding the loss?"):
        SCENES[_k] = (_s, _t.replace(" The profit came back. The loss did not.", ""))
    if _s.startswith("card|The real story"):
        SCENES[_k] = (_s, _t.replace("Recovery can be measured. Trust can't.", "Recovery can be measured. Trust can't. "
                                     "The profit came back. The loss did not."))

# Source footers (ledger rule: every fact card shows its source within 2 s) + cold-open hold.
_SRC = {
    "stat|₹6,430 crore": "Business Standard/PTI, 19 Nov 2019",
    "card|June 2017|The Reserve": "RBI, PCA press releases 2017-2022",
    "card|Central Bank of India|Founded": "Central Bank of India, bank history",
    "card|Sorabji Pochkhanawala": "Wikipedia: Sorabji Pochkhanawala",
    "card|A clerk on": "Wikipedia: Sorabji Pochkhanawala",
    "card|Seeing the ceiling": "Wikipedia: Sorabji Pochkhanawala",
    "card|December 1911": "Central Bank of India, bank history",
    "stat|70+ accounts": "Central Bank of India, bank history",
    "timeline|1921": "Central Bank of India, bank history",
    "card|Sir Sorabji": "Wikipedia: Sorabji Pochkhanawala",
    "card|1963: Burma": "Wikipedia: Central Bank of India",
    "card|19 July 1969": "Wikipedia: Central Bank of India",
    "card|Rajendra Sethia": "Newslaundry, 1 Oct 2019",
    "card|February 2021": "Business Today, June 2021",
    "card|Other banks escape": "Business Standard, Sept 2022",
    "card|The transfer fight": "The Statesman / National Herald, 2022",
    "card|In the bank's own words": "Central Bank of India, Annual Report 2019-20, Sch. 18",
    "stat|₹1.44 lakh crore": "The Pioneer via Kotak Neo, Aug 2026",
    "card|The diamond connection": "The Pioneer via Kotak Neo, Aug 2026",
    "stat|≈ ₹3.8 crore": "RBI penalty orders: 2020, 2022, 2023, 2024, 2026",
    "card|The numbers look better": "Company results via Screener",
    "card|But look closer": "Screener, 7 Dec 2026",
    "card|Three cases": "IANS 2025 · ETV Bharat 2024 · Free Press Journal 2026",
    "card|Who is still holding": "The Pioneer via Kotak Neo · Screener",
}
LABELS = {}
for _k, (_s, _t) in enumerate(SCENES):
    for _p, _v in _SRC.items():
        if _s.startswith(_p) and _k not in DOCS and _k not in NEWS:
            LABELS[_k] = "Source: " + _v
STAT_DELAY = {0: 4.0}

# Human-thread default: the ₹1.44 lakh crore file stack, same shot at three placements.
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith(("stat|₹1.44 lakh crore", "card|Who is still holding", "card|The real story")):
        HERO3D[_k] = "file_stack_0"

# Waterfall proof for the ending (9 Dec): inserted right before "The real story".
_wi = next(k for k, (s, _) in enumerate(SCENES) if s.startswith("card|The real story"))
_W = ("chart|Running total since FY15 (waterfall)",
      "Add it all up. Six years of losses, then five years of profits. Since 2015, the bank's results still sit about "
      "two thousand six hundred and seventy six crore rupees below zero. And that's before counting the public money "
      "that kept it alive.")
def _shift(d): return {(k + 1 if k >= _wi else k): v for k, v in d.items()}
SCENES.insert(_wi, _W); BROLL.insert(_wi, BROLL[_wi - 1]); ART.insert(_wi, ART[_wi - 1])
for _name in ("DOCS", "MAPS", "PHOTOS", "NEWS", "HERO3D", "LABELS", "HOLD", "STAT_FROM", "STAT_DELAY"):
    globals()[_name] = _shift(globals()[_name])

# 9 Dec fix: stray stock footage (boarding pass, Fourier machine) replaced by our own 3D shots until file_stack exists.
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("card|2008 to 2014"): HERO3D[_k] = "chart_crash_0"
    if _s.startswith("stat|₹1.44 lakh crore"): HERO3D[_k] = "loan_files_1"
    if _s.startswith("card|Who is still holding"): HERO3D[_k] = "notes_stack_0"
    if _s.startswith("card|The real story"): HERO3D[_k] = "bank_facade_0"
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("card|The side effect"): HERO3D[_k] = "counter_grille_0"   # was desert/camel stock clip
    if _s.startswith("card|The pattern"): HERO3D[_k] = "evidence_board_0"      # was another bank's (SBI) branch
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("quote|'The PCA framework helped"): HERO3D[_k] = "boardroom_0"   # was a random stock person

# 10 Dec: research-report facts (sourced in the ledger).
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("card|The taxpayer steps in"):
        SCENES[_k] = ("card|The taxpayer steps in|FY18–FY21: ₹19,903 crore of government capital|Sept 2018: ₹2,350 crore; March 2021: share of ₹14,500 crore|Source: Business Standard",
                      _t.replace("Thousands of crores of taxpayer money, in 2018 and again in 2021.",
                                 "Nearly twenty thousand crore rupees of taxpayer money, between 2017 and 2021."))
    if _s.startswith("card|The numbers look better"):
        SCENES[_k] = ("card|The numbers look better|Profit every year since FY22|FY26 net profit: ₹4,369 crore (incl. ₹632 cr one-time tax benefit)|Only 1 of 13 PCA banks to exit without a merger",
                      _t + " And it was the only one of thirteen restricted banks to get out without being merged into another.")
    if _s.startswith("card|But look closer"):
        SCENES[_k] = ("card|But look closer|Share price about ₹34, near or below its book value|10-year share price return: about -9% a year|Taxpayers still own 81%", _t)
LABELS = {k: v for k, v in LABELS.items()}
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("card|The numbers look better"): LABELS[_k] = "Source: bank results filing Apr 2026 · MDPI (2022) PCA study"
# 10 Dec: file-stack signature shot is rendered; back in its three placements.
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith(("stat|₹1.44 lakh crore", "card|Who is still holding", "card|The real story")): HERO3D[_k] = "file_stack_0"

# 11 Dec: tighter cold open (title at ~32 s). Restrictions stay in ch4 (scenes 30-31).
STAT_DELAY = {0: 1.5}
SCENES[1] = ("card|2019|Almost 1 in 5 rupees lent had gone bad",
             "By 2019, almost one in every five rupees it had lent had gone bad.")
SCENES[2] = (SCENES[2][0],
             "And this bank was founded in 1911 by a twenty-rupee clerk who believed Indians should run their own money. So what went wrong?")
LABELS[1] = "Source: Central Bank of India annual report FY19 (gross NPA 19.29%)"
# "Who is still holding the loss?" must show the file stack, not the bank photo.
for _k, (_s, _t) in enumerate(SCENES):
    if _s.startswith("card|Who is still holding"):
        PHOTOS.pop(_k, None)

# 11 Dec v11: simulated-panel fixes. Edits by CURRENT index, then cut and remap.
SCENES[3] = (SCENES[3][0], "This is how it happened. Chapter one. A bank for Indians.")
SCENES[5] = (SCENES[5][0], "Bombay, the 1880s. Indians put their savings into the city's banks. But every person "
             "making a decision inside them is British. Indians can deposit money. They cannot run the bank.")
SCENES[6] = (SCENES[6][0], "In 1881, Sorabji Pochkhanawala is born here. When he is six, his father dies, and the bank "
             "holding the family's savings fails. He learns early what it costs when a bank lets people down.")
SCENES[11] = (SCENES[11][0], SCENES[11][1] + " He died in 1937. Within thirty years, the bank he built would no "
              "longer belong to the people who built it. And ninety years later, it would be in the RBI's cage.")
SCENES[23] = (SCENES[23][0], "Remember the six thousand four hundred crore? Here's where it came from. " + SCENES[23][1])
SCENES[27] = (SCENES[27][0], "The bank said its bad loans were smaller than they really were. The RBI checked. For 2019, "
              "the bank reported net bad loans of about eleven thousand three hundred crore rupees. The RBI's own "
              "inspectors found about thirteen thousand nine hundred. Bankers call that gap divergence.")
SCENES[53] = (SCENES[53][0], "Then the regulator's own findings. Between 2020 and 2026, the RBI fined the bank five "
              "times, about three point eight crore rupees in all. In one case, customers robbed in frauds they had "
              "nothing to do with were left waiting for their money, past the ten days the rules allow. Small money "
              "for a bank this size. So, did the bank ever recover?")
_CUT11 = {4, 12, 13, 51, 52}
_keep = [i for i in range(len(SCENES)) if i not in _CUT11]
_m = {o: n for n, o in enumerate(_keep)}
SCENES = [SCENES[o] for o in _keep]
BROLL = [BROLL[o] for o in _keep]
ART = [ART[o] for o in _keep]
for _name in ("DOCS", "MAPS", "PHOTOS", "NEWS", "HERO3D", "LABELS", "STAT_FROM", "STAT_DELAY"):
    globals()[_name] = {_m[k]: v for k, v in globals()[_name].items() if k in _m}
HINGE = _m[HINGE]
HOLD = {3: 3.0, len(SCENES) - 1: 22.0}
