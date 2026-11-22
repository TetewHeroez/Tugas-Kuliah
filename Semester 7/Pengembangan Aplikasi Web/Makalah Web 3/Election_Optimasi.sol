pragma solidity ^0.4.25;

contract Election {

    address election_authority;
    string election_name;
    string election_description;
    bool status;

    uint8 public numCandidates;
    uint8 public numVoters;

    uint8 public leadingCandidate;
    uint8 public leadingVotes;

    constructor(address authority , string name, string description) public {
        election_authority = authority;
        election_name = name;
        election_description = description;
        status = true;
    }

    modifier owner() {
        require(msg.sender == election_authority);
        _;
    }

    struct Candidate {
        string candidate_name;
        string candidate_description;
        string imgHash;
        uint8 voteCount;
        string email;
    }

    mapping(uint8 => Candidate) public candidates;

    struct Voter {
        bool voted;
        uint8 candidate_id_voted;
    }

    mapping(bytes32 => Voter) voters;

    function addCandidate(
        string candidate_name,
        string candidate_description,
        string imgHash,
        string email
    ) public owner {
        uint8 candidateID = numCandidates++;
        candidates[candidateID] =
            Candidate(candidate_name, candidate_description, imgHash, 0, email);
    }

    function vote(uint8 candidateID, string e) public {
        bytes32 voterKey = keccak256(abi.encodePacked(e));

        require(!voters[voterKey].voted);

        voters[voterKey] = Voter(true, candidateID);
        numVoters++;

        Candidate storage c = candidates[candidateID];
        c.voteCount++;

        if (c.voteCount > leadingVotes) {
            leadingVotes = c.voteCount;
            leadingCandidate = candidateID;
        }
    }

    function winnerCandidate() public view owner returns (uint8) {
        return leadingCandidate;
    }

    function getElectionDetails() public view returns(string, string) {
        return (election_name, election_description);    
    }
}
