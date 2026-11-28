       IDENTIFICATION DIVISION.
       PROGRAM-ID. PADTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-STATUS    PIC X(03).
       01 WS-NAME      PIC X(08).
       PROCEDURE DIVISION.
           MOVE 'A' TO WS-STATUS.
           IF WS-STATUS = 'A'
               DISPLAY 'STATUS IS A'
           END-IF.
           IF WS-STATUS NOT = 'B'
               DISPLAY 'STATUS NOT B'
           END-IF.
           MOVE SPACES TO WS-NAME.
           IF WS-NAME = SPACES
               DISPLAY 'NAME BLANK'
           END-IF.
           MOVE 'BOB' TO WS-NAME.
           IF WS-NAME = 'BOB'
               DISPLAY 'NAME IS BOB'
           END-IF.
           STOP RUN.