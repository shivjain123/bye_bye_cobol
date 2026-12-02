       IDENTIFICATION DIVISION.
       PROGRAM-ID. MVTEST.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-MSG      PIC X(31).
       01 WS-MSG2     PIC X(29).
       01 WS-A        PIC X(04).
       01 WS-B        PIC X(04).
       PROCEDURE DIVISION.
           MOVE 'Unable to lookup Transaction...' TO WS-MSG.
           DISPLAY 'MSG: [' WS-MSG ']'.
           MOVE 'GO to the TO and back to work' TO
                           WS-MSG2.
           DISPLAY 'MSG2: [' WS-MSG2 ']'.
           MOVE 'AB' TO WS-A WS-B.
           DISPLAY 'AB: [' WS-A '][' WS-B ']'.
           STOP RUN.