       IDENTIFICATION DIVISION.
       PROGRAM-ID. UNSTRTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-LINE     PIC X(20).
       01 WS-A        PIC X(06).
       01 WS-B        PIC X(06).
       01 WS-C        PIC X(06).
       PROCEDURE DIVISION.
           MOVE 'RED,GREEN,BLUE' TO WS-LINE.
           UNSTRING WS-LINE DELIMITED BY ',' INTO WS-A WS-B WS-C.
           DISPLAY 'A: [' WS-A ']'.
           DISPLAY 'B: [' WS-B ']'.
           DISPLAY 'C: [' WS-C ']'.
           MOVE 'X' TO WS-A.
           MOVE 'X' TO WS-B.
           MOVE 'X' TO WS-C.
           MOVE 'ONE,,TWO' TO WS-LINE.
           UNSTRING WS-LINE DELIMITED BY ALL ','
               INTO WS-A WS-B WS-C.
           DISPLAY 'A2: [' WS-A ']'.
           DISPLAY 'B2: [' WS-B ']'.
           DISPLAY 'C2: [' WS-C ']'.
           MOVE 'P,Q;R' TO WS-LINE.
           UNSTRING WS-LINE DELIMITED BY ',' OR ';'
               INTO WS-A WS-B WS-C.
           DISPLAY 'A3: [' WS-A ']'.
           DISPLAY 'B3: [' WS-B ']'.
           DISPLAY 'C3: [' WS-C ']'.
           STOP RUN.