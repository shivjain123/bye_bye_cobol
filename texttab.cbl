       IDENTIFICATION DIVISION.
       PROGRAM-ID. TEXTTAB.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT TAB-FILE ASSIGN TO 'texttab.txt'
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD TAB-FILE.
       01 TAB-REC.
          05 TAB-NAME PIC X(4) OCCURS 3 TIMES.
       WORKING-STORAGE SECTION.
       01 WS-I PIC 9 VALUE 0.
       01 WS-NAMES.
          05 WS-NAME PIC X(5) OCCURS 3 TIMES.
       01 WS-NAMES-TEXT REDEFINES WS-NAMES PIC X(15).
       01 WS-ROWS.
          05 WS-ROW OCCURS 2 TIMES.
             10 WS-CODE PIC X(2).
             10 WS-AMT PIC 99.
       01 WS-ROWS-TEXT REDEFINES WS-ROWS PIC X(8).
       01 WS-ST.
          05 WS-STAT PIC X VALUE 'N' OCCURS 3 TIMES.
       01 WS-OUT PIC X(8).
       PROCEDURE DIVISION.
       MAIN-PARA.
           DISPLAY 'START [' WS-NAMES-TEXT ']'
           MOVE 'ANN' TO WS-NAME(1)
           MOVE 'BOB' TO WS-NAME(2)
           MOVE 'CY' TO WS-NAME(3)
           DISPLAY 'NAMES [' WS-NAMES-TEXT ']'
           MOVE WS-NAME(2) TO WS-OUT
           DISPLAY 'OUT [' WS-OUT ']'
           IF WS-NAME(2) NOT = 'BOBBY'
               DISPLAY 'DIFF'
           END-IF
           PERFORM VARYING WS-I FROM 1 BY 1 UNTIL WS-I > 3
               DISPLAY WS-I '[' WS-NAME(WS-I) ']'
               IF WS-NAME(WS-I) = 'BOB'
                   DISPLAY 'FOUND BOB AT ' WS-I
               END-IF
           END-PERFORM
           MOVE SPACES TO WS-NAME(2)
           DISPLAY 'NAMES [' WS-NAMES-TEXT ']'
           MOVE '12' TO WS-CODE(1)
           MOVE 7 TO WS-AMT(1)
           MOVE 'CD' TO WS-CODE(2)
           MOVE 42 TO WS-AMT(2)
           DISPLAY 'ROWS [' WS-ROWS-TEXT ']'
           IF WS-CODE(1) IS NUMERIC
               DISPLAY 'CODE1 NUM'
           ELSE
               DISPLAY 'CODE1 NOT'
           END-IF
           IF WS-CODE(2) IS NUMERIC
               DISPLAY 'CODE2 NUM'
           ELSE
               DISPLAY 'CODE2 NOT'
           END-IF
           DISPLAY 'ST ' WS-STAT(1) WS-STAT(2) WS-STAT(3)
           MOVE 'Y' TO WS-STAT(2)
           DISPLAY 'ST ' WS-STAT(1) WS-STAT(2) WS-STAT(3)
           INITIALIZE WS-ST
           DISPLAY 'ST [' WS-ST ']'
           OPEN OUTPUT TAB-FILE
           MOVE 'AAAA' TO TAB-NAME(1)
           MOVE 'BB' TO TAB-NAME(2)
           MOVE 'C' TO TAB-NAME(3)
           WRITE TAB-REC
           CLOSE TAB-FILE
           STOP RUN.
