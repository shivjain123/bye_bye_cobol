       IDENTIFICATION DIVISION.
       PROGRAM-ID. STRTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-FIRST    PIC X(08).
       01 WS-LAST     PIC X(08).
       01 WS-OUT      PIC X(20).
       01 WS-DATE     PIC X(10).
       PROCEDURE DIVISION.
           MOVE 'ANNA' TO WS-FIRST.
           MOVE 'LEE' TO WS-LAST.
           MOVE '....................' TO WS-OUT.
           STRING WS-FIRST DELIMITED BY SPACE
                  '-' DELIMITED BY SIZE
                  WS-LAST DELIMITED BY SPACE
               INTO WS-OUT.
           DISPLAY 'OUT: [' WS-OUT ']'.
           MOVE '2025-04-29' TO WS-DATE.
           MOVE SPACES TO WS-OUT.
           STRING WS-DATE DELIMITED BY '-' ' / ' DELIMITED BY SIZE
               WS-DATE DELIMITED BY SIZE
               INTO WS-OUT.
           DISPLAY 'OUT2: [' WS-OUT ']'.
           STRING 'ABCDEFGHIJKL' DELIMITED BY SIZE INTO WS-FIRST.
           DISPLAY 'TRUNC: [' WS-FIRST ']'.
           STOP RUN.