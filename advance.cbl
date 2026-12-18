       IDENTIFICATION DIVISION.
       PROGRAM-ID. ADVANCE.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT RPT-FILE ASSIGN TO 'advance.txt'
               ORGANIZATION IS LINE SEQUENTIAL.
           SELECT RPT-IN ASSIGN TO 'advance.txt'
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD RPT-FILE.
       01 RPT-REC PIC X(20).
       FD RPT-IN.
       01 RPT-IN-REC PIC X(20).
       WORKING-STORAGE SECTION.
       01 WS-LINE PIC X(20).
       01 WS-EOF PIC X VALUE 'N'.
       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN OUTPUT RPT-FILE
           MOVE 'TITLE' TO RPT-REC
           WRITE RPT-REC AFTER ADVANCING PAGE
           MOVE 'LINE ONE' TO RPT-REC
           WRITE RPT-REC
               AFTER ADVANCING 2 LINES
           MOVE 'LINE TWO' TO RPT-REC
           WRITE RPT-REC AFTER ADVANCING 1 LINE
           MOVE 'LINE THREE' TO RPT-REC
           WRITE RPT-REC BEFORE ADVANCING 2 LINES
           MOVE 'LINE FOUR' TO RPT-REC
           WRITE RPT-REC
           MOVE 'END' TO WS-LINE
           WRITE RPT-REC FROM WS-LINE AFTER ADVANCING 3 LINES
           CLOSE RPT-FILE
           OPEN INPUT RPT-IN
           PERFORM UNTIL WS-EOF = 'Y'
               READ RPT-IN
                   AT END
                       MOVE 'Y' TO WS-EOF
                   NOT AT END
                       INSPECT RPT-IN-REC REPLACING ALL X'0C' BY '~'
                       DISPLAY '[' FUNCTION TRIM(RPT-IN-REC) ']'
               END-READ
           END-PERFORM
           CLOSE RPT-IN
           STOP RUN.
