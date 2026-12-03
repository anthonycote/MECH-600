\NeedsTeXFormat{LaTeX2e}
\ProvidesClass{mech501report}[2026/10/12 MECH 501/600 Report Class]

\DeclareOption*{\PassOptionsToClass{\CurrentOption}{article}}
\ProcessOptions\relax
\LoadClass[11pt,letterpaper]{article}

% Page layout
\RequirePackage[margin=1in]{geometry}

% Single spacing
\RequirePackage{setspace}
\singlespacing

% Math and figures
\RequirePackage{amsmath,amssymb}
\RequirePackage{graphicx}
\RequirePackage{booktabs}
\RequirePackage{float}

% Captions
\RequirePackage{caption}
\captionsetup{font=small,labelfont=bf}

% Links
\RequirePackage[colorlinks=true,linkcolor=blue,citecolor=blue,urlcolor=blue]{hyperref}

% Compact sections
\RequirePackage{titlesec}
\titlespacing*{\section}{0pt}{1ex}{0.5ex}
\titlespacing*{\subsection}{0pt}{0.8ex}{0.4ex}

% Paragraph formatting
\setlength{\parindent}{15pt}
\setlength{\parskip}{0pt}

% Float spacing
\setlength{\textfloatsep}{10pt}
\setlength{\floatsep}{8pt}
\setlength{\intextsep}{8pt}

% More generous float placement so figures stay near their reference
% instead of being pushed onto a separate float page.
\renewcommand{\topfraction}{0.9}
\renewcommand{\bottomfraction}{0.8}
\renewcommand{\textfraction}{0.07}
\renewcommand{\floatpagefraction}{0.7}
\renewcommand{\dbltopfraction}{0.9}       % double-column (figure*) floats
\renewcommand{\dblfloatpagefraction}{0.6}
\setcounter{topnumber}{3}
\setcounter{bottomnumber}{2}
\setcounter{totalnumber}{5}
\setcounter{dbltopnumber}{3}

% Allow full-width (figure*) floats at the BOTTOM of a page, not only the top,
% so they can sit near their reference instead of on a separate float page.
\RequirePackage{dblfloatfix}

\RequirePackage{enumitem}
% Tight lists globally
\setlist{
    topsep=1pt,
    itemsep=1pt,
    parsep=0pt,
    partopsep=0pt
}

% Enumerate specific settings
\setlist[enumerate]{
    leftmargin=*,
    labelsep=0.5em
}

% Itemize specific settings
\setlist[itemize]{
    leftmargin=*,
    labelsep=0.5em
}

% Variables students set
\newcommand{\studentnames}[1]{\def\@studentnames{#1}}
\newcommand{\coursecode}[1]{\def\@coursecode{#1}}
\newcommand{\projecttitle}[1]{\def\@projecttitle{#1}}
\projecttitle{Project Report}
\studentnames{Students}
\coursecode{MECH 501/600}

% Custom title
\newcommand{\@reportabstract}{}
\newcommand{\reportabstract}[1]{\gdef\@reportabstract{#1}}
\newcommand{\@graphicalabstract}{}
\newcommand{\graphicalabstract}[1]{\gdef\@graphicalabstract{#1}}

\renewcommand{\maketitle}{%
\thispagestyle{empty}%
\twocolumn[{%
\noindent\begin{center}%
\begin{tabular}{@{}p{0.72\textwidth}@{\hspace{0.03\textwidth}}p{0.22\textwidth}@{}}%
\raggedright
{\LARGE\bfseries \@title\par}
\vspace{0.8em}
{\large \renewcommand{\and}{\par}\@studentnames\par}
\vspace{0.4em}
{\small \@date\par}
&
\raggedleft
\includegraphics[width=\linewidth]{logos/logoMcGill-eps-converted-to.pdf}
\end{tabular}

\ifx\@graphicalabstract\@empty\else
\vspace{1.2em}
\hrule
\vspace{1.2em}

\begin{minipage}{0.9\textwidth}
\begin{center}
    {\bfseries\scshape Graphical Abstract}
    \@graphicalabstract
\end{center}
\end{minipage}
\vspace{0.6em}
\fi

\vspace{1.2em}
\hrule
\vspace{1.2em}

\ifx\@reportabstract\@empty\else
\begin{minipage}{0.9\textwidth}
\begin{center}
{\bfseries\scshape Abstract}
\end{center}
\small
\@reportabstract
\end{minipage}
\vspace{1em}
\fi
\end{center}%
}]%

\clearpage
\setcounter{page}{1}%
\pagestyle{fancy}%
}

% running header
\RequirePackage{fancyhdr}
\RequirePackage{graphicx}
% Header setup
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small \@studentnames}
\fancyhead[C]{\small \@coursecode\ -- \@projecttitle}
\fancyhead[R]{\includegraphics[height=0.45cm]{logos/logoMcGill.eps}}
\fancyfoot[C]{\thepage}
\renewcommand{\headrulewidth}{0.4pt}


% -------------------------
% PAGE LIMIT WARNING
% -------------------------
\AtEndDocument{
    \ifnum\value{page}>5
        \typeout{****************************************}
        \typeout{MECH 501/600 WARNING: REPORT EXCEEDS 5 PAGES}
        \typeout{****************************************}
        \thispagestyle{empty}
        \begin{center}
        \vspace*{3cm}
        {\Huge \textcolor{red}{\textbf{Warning}}}\\[1cm]
        {\Large This report exceeds the 5 page limit.}\\[1cm]
        Total pages: \thepage
        \end{center}
    \fi
}